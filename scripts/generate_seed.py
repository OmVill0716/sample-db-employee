#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate the Japanese fictional seed SQL from the raw CTU Employee dump.

Outputs one directory per DB engine under seeds/: mariadb, mysql, postgres,
sqlserver. The data is identical; only the SQL dialect differs.

This script is for maintainers. Consumers use the committed seeds/ SQL and do
not need the raw dump. The generated SQL is a derivative of the Employees
Sample Database and is licensed under CC BY-SA 3.0 (see NOTICE.md); this
script itself and the name lists below are independently authored (MIT).

Usage:
    python3 -I scripts/generate_seed.py --dump /path/to/dump-employee-202612041551.sql

Rules (decided with the repository owner on 2026-12-06):
- Employees: all 24 department managers + the first 76 other employees by
  emp_no (100 in total). All history rows of those employees are kept.
- emp_no / dept_no are kept unchanged.
- first_name / last_name: fictional Japanese names assigned deterministically
  from the lists below (no real-person data). gender is kept.
- dept_name / title: translated with fixed 1:1 tables.
- salary: original value x 100, treated as annual salary in JPY.
- dates: every date shifted by +24 years, except the sentinel 9999-01-01.
"""
import argparse
import datetime
import hashlib
import os
import re
import sys

EXPECTED_SHA256 = "485e86a6ba2dcf290a2c54a87cc3d9b7627bd4b3ed8b00b42c0673916be4ea34"
MANAGER_COUNT_EXPECTED = 24
OTHER_EMPLOYEES = 76
YEAR_SHIFT = 24
SALARY_FACTOR = 100
SENTINEL_DATE = "9999-01-01"

DEPARTMENTS_JA = {
    "Marketing": "マーケティング部",
    "Finance": "経理部",
    "Human Resources": "人事部",
    "Production": "製造部",
    "Development": "開発部",
    "Quality Management": "品質管理部",
    "Sales": "営業部",
    "Research": "研究部",
    "Customer Service": "カスタマーサービス部",
}

TITLES_JA = {
    "Staff": "一般社員",
    "Senior Staff": "主任",
    "Assistant Engineer": "アシスタントエンジニア",
    "Engineer": "エンジニア",
    "Senior Engineer": "シニアエンジニア",
    "Technique Leader": "テクニカルリーダー",
    "Manager": "部長",
}

# Common Japanese surnames (generic, not tied to any real individual).
SURNAMES = """
佐藤 鈴木 高橋 田中 伊藤 渡辺 山本 中村 小林 加藤
吉田 山田 佐々木 山口 松本 井上 木村 林 斎藤 清水
山崎 森 池田 橋本 阿部 石川 山下 中島 石井 小川
前田 岡田 長谷川 藤田 後藤 近藤 村上 遠藤 青木 坂本
斉藤 福田 太田 西村 藤井 金子 岡本 藤原 中野 三浦
原田 中川 松田 竹内 小野 田村 中山 和田 石田 森田
上田 原 柴田 酒井 工藤 横山 宮崎 宮本 内田 高木
安藤 島田 谷口 大野 高田 丸山 今井 河野 藤本 村田
武田 上野 杉山 増田 小山 大塚 平野 菅原 久保 松井
千葉 岩崎 桜井 木下 野口 松尾 菊地 野村 新井 渡部
""".split()

GIVEN_NAMES = {
    "M": """
    大輔 翔太 拓也 健太 直樹 和也 達也 雄太 誠 亮
    剛 健一 浩二 隆 修 学 聡 洋平 慎也 悠斗
    蓮 湊 大翔 陽斗 樹 悠真 颯太 陸 海斗 匠
    浩之 博之 正樹 秀樹 哲也 康介 智也 祐介 竜也 恭平
    航 光 啓太 雅人 俊介 純一 晃 忠 進 豊
    """.split(),
    "F": """
    陽子 恵子 由美 久美子 真由美 明美 直美 智子 裕子 美穂
    愛 彩 舞 恵 綾 麻衣 沙織 美咲 結衣 葵
    陽菜 凛 結菜 芽依 楓 美月 さくら 七海 優花 花
    香織 佳奈 千尋 奈々 瞳 理恵 亜希子 純子 洋子 典子
    """.split(),
}

TUPLE_RE = re.compile(r"\(([^()]*)\)")
TABLES = ["employees", "departments", "dept_emp", "dept_manager", "titles", "salaries"]
PRIMARY_KEYS = {
    "employees": ("emp_no",),
    "departments": ("dept_no",),
    "dept_emp": ("emp_no", "dept_no"),
    "dept_manager": ("emp_no", "dept_no"),
    "titles": ("emp_no", "title", "from_date"),
    "salaries": ("emp_no", "from_date"),
}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_value(raw):
    raw = raw.strip()
    if raw == "NULL":
        return None
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]
    return raw


def read_dump(path):
    rows = {t: [] for t in TABLES}
    table = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("INSERT INTO `"):
                table = line.split("`")[1]
                continue
            if table and line.startswith("("):
                for m in TUPLE_RE.finditer(line):
                    vals = m.group(1)
                    if "\\" in vals or "''" in vals:
                        sys.exit(f"unexpected escaped value in {table}: {vals}")
                    rows[table].append([parse_value(v) for v in vals.split(",")])
            else:
                table = None
    return rows


def shift_date(value):
    if value is None or value == SENTINEL_DATE:
        return value
    d = datetime.date.fromisoformat(value)
    return d.replace(year=d.year + YEAR_SHIFT).isoformat()


ENGINES = ("mariadb", "mysql", "postgres", "sqlserver")
# SQL Server: at most 1000 rows per INSERT ... VALUES statement.
SQLSERVER_CHUNK = 1000


def q(value, engine="mariadb"):
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return str(value)
    if engine in ("mariadb", "mysql"):
        return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"
    escaped = "'" + str(value).replace("'", "''") + "'"
    return "N" + escaped if engine == "sqlserver" else escaped


def ident(name, engine):
    if engine in ("mariadb", "mysql"):
        return f"`{name}`"
    if engine == "postgres":
        return f'"{name}"'
    return f"[{name}]"


HEADER = """-- SPDX-License-Identifier: CC-BY-SA-3.0
-- Japanese fictional test data derived from the Employees Sample Database
-- (Copyright (C) 2007,2008, MySQL AB; original data: Fusheng Wang and
-- Carlo Zaniolo; schema: Giuseppe Maxia; conversion: Patrick Crews),
-- as obtained from CTU Employee (by Jan Motl), 2026-12-04.
-- License: CC BY-SA 3.0 Unported, https://creativecommons.org/licenses/by-sa/3.0/
-- See NOTICE.md for attribution and the modification history.
-- Modified: subset of 100 employees, fictional Japanese names, translated
-- department names / titles, salary x100 (annual JPY), dates +24 years.
-- Synthetic data; resemblance to real persons is coincidental.
-- GENERATED by scripts/generate_seed.py -- do not edit by hand.

"""


def chunks(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def write_seed_sqlserver(path, table, columns, rows, keys, key_values):
    t = ident(table, "sqlserver")
    cols = ", ".join(ident(c, "sqlserver") for c in columns)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(HEADER)
        f.write("-- Dialect: SQL Server (T-SQL). INSERT is split into chunks of at most 1000 rows.\n")
        f.write("-- +goose Up\n")
        for part in chunks(rows, SQLSERVER_CHUNK):
            values = ",\n".join("(" + ", ".join(q(v, "sqlserver") for v in r) + ")" for r in part)
            f.write(f"INSERT INTO {t} ({cols}) VALUES\n{values};\n\n")
        f.write("-- +goose Down\n")
        key_cols = ", ".join(ident(k, "sqlserver") for k in keys)
        on = " AND ".join(f"t.{ident(k, 'sqlserver')} = k.{ident(k, 'sqlserver')}" for k in keys)
        for part in chunks(key_values, SQLSERVER_CHUNK):
            key_rows = ",\n".join("(" + ", ".join(q(v, "sqlserver") for v in key) + ")" for key in part)
            f.write(f"DELETE t FROM {t} AS t\nJOIN (VALUES\n{key_rows}\n) AS k ({key_cols})\nON {on};\n")


def write_seed(path, table, columns, rows, engine="mariadb"):
    keys = PRIMARY_KEYS[table]
    key_indexes = [columns.index(key) for key in keys]
    key_values = [tuple(row[i] for i in key_indexes) for row in rows]
    if len(set(key_values)) != len(key_values):
        sys.exit(f"duplicate primary key in generated {table} seed")
    if engine == "sqlserver":
        write_seed_sqlserver(path, table, columns, rows, keys, key_values)
        return
    # mariadb / mysql / postgres share the same statement shape.
    def qe(v):
        return q(v, engine)
    t = ident(table, engine)
    cols = ", ".join(ident(c, engine) for c in columns)
    values = ",\n".join("(" + ", ".join(qe(v) for v in r) + ")" for r in rows)
    if len(keys) == 1:
        predicate = f"{ident(keys[0], engine)} IN (" + ", ".join(qe(key[0]) for key in key_values) + ")"
    else:
        key_columns = ", ".join(ident(key, engine) for key in keys)
        key_tuples = ",\n".join("(" + ", ".join(qe(value) for value in key) + ")" for key in key_values)
        predicate = f"({key_columns}) IN (\n{key_tuples}\n)"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(HEADER)
        if engine == "postgres":
            f.write("-- Dialect: PostgreSQL.\n")
        f.write("-- +goose Up\n")
        f.write(f"INSERT INTO {t} ({cols}) VALUES\n{values};\n\n")
        f.write("-- +goose Down\n")
        f.write(f"DELETE FROM {t} WHERE {predicate};\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dump", required=True, help="path to dump-employee-202612041551.sql")
    ap.add_argument("--out-root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "seeds"),
                    help="output root; one sub-directory per engine is written")
    args = ap.parse_args()

    digest = sha256_of(args.dump)
    if digest != EXPECTED_SHA256:
        sys.exit(f"SHA-256 mismatch: {digest} (expected {EXPECTED_SHA256})")

    rows = read_dump(args.dump)
    managers = sorted({int(r[1]) for r in rows["dept_manager"]})
    if len(managers) != MANAGER_COUNT_EXPECTED:
        sys.exit(f"unexpected manager count: {len(managers)}")
    others = sorted(int(r[0]) for r in rows["employees"] if int(r[0]) not in managers)[:OTHER_EMPLOYEES]
    selected = set(managers) | set(others)
    if len(selected) != len(managers) + OTHER_EMPLOYEES or len(SURNAMES) < len(selected):
        sys.exit("selection / surname list size mismatch")

    # employees: (emp_no, birth_date, first_name, last_name, gender, hire_date)
    emps = sorted((r for r in rows["employees"] if int(r[0]) in selected), key=lambda r: int(r[0]))
    counters = {"M": 0, "F": 0}
    out_emps = []
    for i, (emp_no, birth, _fn, _ln, gender, hire) in enumerate(emps):
        given_list = GIVEN_NAMES[gender]
        given = given_list[counters[gender] % len(given_list)]
        counters[gender] += 1
        out_emps.append([int(emp_no), shift_date(birth), given, SURNAMES[i], gender, shift_date(hire)])

    out_depts = sorted([r[0], DEPARTMENTS_JA[r[1]]] for r in rows["departments"])
    out_de = sorted(([int(r[0]), r[1], shift_date(r[2]), shift_date(r[3])]
                     for r in rows["dept_emp"] if int(r[0]) in selected), key=lambda r: (r[0], r[1]))
    out_dm = sorted(([r[0], int(r[1]), shift_date(r[2]), shift_date(r[3])]
                     for r in rows["dept_manager"] if int(r[1]) in selected), key=lambda r: (r[1], r[0]))
    out_ti = sorted(([int(r[0]), TITLES_JA[r[1]], shift_date(r[2]), shift_date(r[3])]
                     for r in rows["titles"] if int(r[0]) in selected), key=lambda r: (r[0], r[2], r[1]))
    out_sa = sorted(([int(r[0]), int(r[1]) * SALARY_FACTOR, shift_date(r[2]), shift_date(r[3])]
                     for r in rows["salaries"] if int(r[0]) in selected), key=lambda r: (r[0], r[2]))

    specs = [
        ("00001_seed_employees.sql", "employees", ["emp_no", "birth_date", "first_name", "last_name", "gender", "hire_date"], out_emps),
        ("00002_seed_departments.sql", "departments", ["dept_no", "dept_name"], out_depts),
        ("00003_seed_dept_emp.sql", "dept_emp", ["emp_no", "dept_no", "from_date", "to_date"], out_de),
        ("00004_seed_dept_manager.sql", "dept_manager", ["dept_no", "emp_no", "from_date", "to_date"], out_dm),
        ("00005_seed_titles.sql", "titles", ["emp_no", "title", "from_date", "to_date"], out_ti),
        ("00006_seed_salaries.sql", "salaries", ["emp_no", "salary", "from_date", "to_date"], out_sa),
    ]
    for engine in ENGINES:
        out = os.path.join(args.out_root, engine)
        os.makedirs(out, exist_ok=True)
        for name, table, cols, data in specs:
            write_seed(os.path.join(out, name), table, cols, data, engine)
    for name, table, cols, data in specs:
        print(f"{name}: {len(data)} rows")
    print(f"engines: {', '.join(ENGINES)}")
    print(f"total: {sum(len(s[3]) for s in specs)} rows")


if __name__ == "__main__":
    main()
