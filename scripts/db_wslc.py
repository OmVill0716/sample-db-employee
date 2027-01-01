# SPDX-License-Identifier: MIT
"""Run the shared employee DB tasks with Microsoft WSL Containers."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import time
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
OWNER_LABEL = "org.sample-db-employee.project"
PORTS = {"mariadb": 3306, "mysql": 3306, "postgres": 5432, "sqlserver": 1433}
DATA_DIRS = {
    "mariadb": "/var/lib/mysql",
    "mysql": "/var/lib/mysql",
    "postgres": "/var/lib/postgresql",
    "sqlserver": "/var/opt/mssql",
}
SQLCMD = "/opt/mssql-tools18/bin/sqlcmd"
HEALTH = {
    "mariadb": "healthcheck.sh --connect --innodb_initialized",
    "mysql": (
        'MYSQL_PWD="$MYSQL_PASSWORD" mysql -h 127.0.0.1 -u "$MYSQL_USER" '
        """-D "$MYSQL_DATABASE" -e 'SELECT 1' >/dev/null"""
    ),
    "postgres": """pg_isready -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null""",
    "sqlserver": (
        f'SQLCMDPASSWORD="$MSSQL_SA_PASSWORD" {SQLCMD} '
        "-C -S localhost -U sa -b -Q 'SELECT 1' >/dev/null"
    ),
}
GOOSE_ACTIONS = {
    "migrate": ("up",),
    "rollback": ("down",),
    "seed": ("-dir", "/seeds", "-no-versioning", "up"),
    "unseed": ("-dir", "/seeds", "-no-versioning", "reset"),
    "status": ("status",),
}


def setting(name, default=""):
    return os.environ.get(name) or default


def wslc(*args, capture=False):
    result = subprocess.run(
        ["wslc.exe", *args], check=False,
        stdout=subprocess.PIPE if capture else None,
    )
    if result.returncode:
        # Keep passwords out of error messages and tracebacks.
        raise RuntimeError(f"wslc {args[0]} failed (exit {result.returncode})")
    if capture:
        output = result.stdout.decode("utf-8-sig").strip()
        if output.startswith("["):
            return json.loads(output)
        # wslc 3.0 emits one JSON object per line for list and inspect.
        return [json.loads(line) for line in output.splitlines() if line.strip()]


def run_image(options, variables, image, *command):
    # The env file keeps database credentials out of the command line.
    with TemporaryDirectory(prefix="employee-wslc-") as directory:
        env_file = Path(directory) / "container.env"
        if any("\n" in value or "\r" in value for value in variables.values()):
            raise ValueError("DB settings must not contain newlines")
        env_file.write_text(
            "".join(f"{key}={value}\n" for key, value in variables.items()),
            encoding="utf-8", newline="\n",
        )
        wslc("run", *options, "--env-file", str(env_file), image, *command)


class Database:
    def __init__(self, engine):
        self.engine = engine
        self.port = PORTS[engine]
        repository = "mcr.microsoft.com/mssql/server" if engine == "sqlserver" else engine
        self.image = setting("DB_IMAGE", f"{repository}:latest")
        self.goose_image = setting("GOOSE_IMAGE", "ghcr.io/pressly/goose:v3.30.2")
        self.project = setting("COMPOSE_PROJECT_NAME", "sample-db-employee")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", self.project):
            raise ValueError("COMPOSE_PROJECT_NAME must be a valid Compose project name")
        self.scope = f"{self.project}-{engine}"
        self.container = f"{self.scope}-db"
        self.network = f"{self.scope}-net"
        self.volume = f"{self.scope}-data"
        self.owner = f"{OWNER_LABEL}={self.scope}"
        self.name = setting("DB_NAME", "employee")
        self.user = setting("DB_USER", "employee")
        self.password = setting("DB_PASSWORD")
        self.root_password = setting("DB_ROOT_PASSWORD")
        host = setting("DB_HOST_BIND", "127.0.0.1")
        port = setting("DB_PORT", str(self.port))
        self.publish = f"{host}:{port}:{self.port}"

    def inspect_owned(self, kind, name):
        container = kind == "container"
        options = ("--all",) if container else ()
        entries = wslc(kind, "ls", *options, "--format", "json", capture=True)
        name_key = "Names" if container else "Name"
        if not any(entry.get(name_key) == name for entry in entries or []):
            return None
        item, = wslc(kind, "inspect", "--format", "json", name, capture=True)
        labels = (item.get("Config") if container else item).get("Labels") or {}
        if labels.get(OWNER_LABEL) != self.scope:
            raise RuntimeError(f"Refusing to use an unrelated {kind}: {name}")
        return item

    def db_environment(self):
        if not self.password:
            raise ValueError("DB_PASSWORD is required (see .env.example)")
        if self.engine == "postgres":
            return {
                "POSTGRES_DB": self.name, "POSTGRES_USER": self.user,
                "POSTGRES_PASSWORD": self.password, "POSTGRES_INITDB_ARGS": "--encoding=UTF8",
            }
        if not self.root_password:
            raise ValueError("DB_ROOT_PASSWORD is required (see .env.example)")
        if self.engine == "sqlserver":
            identifiers = (self.name, self.user)
            if not all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,127}", name) for name in identifiers):
                raise ValueError("SQL Server DB_NAME and DB_USER must be plain SQL identifiers")
            if "'" in self.password or "$(" in self.password:
                raise ValueError("SQL Server DB_PASSWORD must not contain an apostrophe or a sqlcmd variable")
            return {
                "ACCEPT_EULA": setting("MSSQL_ACCEPT_EULA"),
                "MSSQL_PID": setting("MSSQL_PID", "Developer"),
                "MSSQL_SA_PASSWORD": self.root_password,
                "DB_NAME": self.name, "DB_USER": self.user, "DB_PASSWORD": self.password,
            }
        prefix = self.engine.upper()
        return {
            f"{prefix}_DATABASE": self.name, f"{prefix}_USER": self.user,
            f"{prefix}_PASSWORD": self.password, f"{prefix}_ROOT_PASSWORD": self.root_password,
        }

    def wait_until_ready(self):
        deadline = time.monotonic() + 330
        while time.monotonic() < deadline:
            item, = wslc("container", "inspect", "--format", "json", self.container, capture=True)
            state = item["State"]
            health = (state.get("Health") or {}).get("Status")
            if health == "healthy":
                return
            if not state["Running"] or health == "unhealthy":
                break
            time.sleep(2)
        raise RuntimeError(f"DB did not become healthy. See wslc logs {self.container}")

    def start(self):
        variables = self.db_environment()
        if self.engine == "sqlserver" and variables["ACCEPT_EULA"] != "Y":
            raise ValueError("The user must set MSSQL_ACCEPT_EULA=Y to accept the SQL Server EULA")
        existing = self.inspect_owned("container", self.container)
        if existing:
            config = existing["Config"]
            environment = dict(entry.split("=", 1) for entry in config["Env"])
            if (
                config["Image"] != self.image
                or config["Labels"].get("org.sample-db-employee.publish") != self.publish
                or any(environment.get(key) != value for key, value in variables.items())
            ):
                raise RuntimeError(
                    f"Settings differ from {self.container}; choose a new COMPOSE_PROJECT_NAME"
                )
            if not existing["State"]["Running"]:
                wslc("start", self.container)
        else:
            if not self.inspect_owned("network", self.network):
                wslc("network", "create", "--label", self.owner, self.network)
            if not self.inspect_owned("volume", self.volume):
                wslc("volume", "create", "--label", self.owner, self.volume)
            target = DATA_DIRS[self.engine]
            command = ()
            if self.engine in ("mariadb", "mysql"):
                command = ("--character-set-server=utf8mb4", "--collation-server=utf8mb4_unicode_ci")
            run_image(
                [
                    "--detach", "--name", self.container, "--label", self.owner,
                    "--label", f"org.sample-db-employee.publish={self.publish}",
                    "--network", self.network, "--network-alias", "employee-db",
                    "--publish", self.publish, "--volume", f"{self.volume}:{target}",
                    "--health-cmd", HEALTH[self.engine], "--health-interval", "5s",
                    "--health-timeout", "5s", "--health-retries", "60",
                    "--health-start-period", "10s",
                ],
                variables, self.image, *command,
            )
        self.wait_until_ready()
        if self.engine == "sqlserver":
            self.initialize_sqlserver()

    def initialize_sqlserver(self):
        # Use the same idempotent initialization SQL as the Compose backend.
        source = ROOT / "compose" / "sqlserver-init.sql"
        run_image(
            [
                "--rm", "--network", self.network, "--entrypoint", SQLCMD,
                "--mount", f"type=bind,source={source},target=/init.sql,readonly",
            ],
            {
                "SQLCMDPASSWORD": self.root_password,
                "DB_NAME": self.name, "DB_USER": self.user, "DB_PASSWORD": self.password,
            },
            self.image, "-C", "-S", "employee-db", "-U", "sa", "-b", "-i", "/init.sql",
        )

    def stop(self):
        instance = self.inspect_owned("container", self.container)
        if instance and instance["State"]["Running"]:
            wslc("stop", instance["Id"])

    def goose(self, action):
        instance = self.inspect_owned("container", self.container)
        if not instance or not instance["State"]["Running"]:
            raise RuntimeError("DB is stopped; run task db:start first")
        self.db_environment()
        if self.engine == "postgres":
            driver = "postgres"
            dsn = (
                f"postgres://{self.user}:{self.password}@employee-db:{self.port}/"
                f"{self.name}?sslmode=disable"
            )
        elif self.engine == "sqlserver":
            driver = "mssql"
            dsn = (
                f"sqlserver://{self.user}:{quote(self.password, safe='')}@employee-db:{self.port}"
                f"?database={self.name}&TrustServerCertificate=true"
            )
        else:
            driver = "mysql"
            dsn = (
                f"{self.user}:{self.password}@tcp(employee-db:{self.port})/"
                f"{self.name}?parseTime=true&multiStatements=true"
            )
        options = ["--rm", "--network", self.network]
        for folder in ("migrations", "seeds"):
            source = ROOT / folder / self.engine
            options.extend(["--mount", f"type=bind,source={source},target=/{folder},readonly"])
        run_image(
            options, {"GOOSE_DRIVER": driver, "GOOSE_DBSTRING": dsn, "GOOSE_MIGRATION_DIR": "/migrations"},
            self.goose_image, *GOOSE_ACTIONS[action],
        )

    def status(self):
        instance = self.inspect_owned("container", self.container)
        if not instance:
            print(f"{self.container}: absent")
            return
        print(f"{self.container}: {instance['State']['Status']}", flush=True)
        if instance["State"]["Running"]:
            image, = wslc("image", "inspect", "--format", "json", instance["Image"], capture=True)
            print(f"configured : {instance['Config']['Image']}")
            print(f"image id   : {instance['Image']}")
            print(f"digests    : {' '.join(image.get('RepoDigests') or [])}", flush=True)
            self.goose("status")

    def images(self):
        print(f"DB_ENGINE={self.engine}\nbackend: wslc\n{self.image}\n{self.goose_image}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=tuple(PORTS))
    parser.add_argument("action", choices=("image", "start", "stop", *GOOSE_ACTIONS))
    args = parser.parse_args([setting("EMPLOYEE_WSLC_ENGINE"), setting("EMPLOYEE_WSLC_ACTION")])
    try:
        database = Database(args.engine)
        if args.action in ("migrate", "rollback", "seed", "unseed"):
            database.goose(args.action)
        else:
            operation = {
                "image": database.images, "start": database.start,
                "stop": database.stop, "status": database.status,
            }
            operation[args.action]()
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
