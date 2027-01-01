# Sample DB — Employee

言語・フレームワーク非依存の従業員管理システム向け共通データベース。CTU Employee を基にした日本向けの架空テストデータ（従業員100人）と、スキーマのマイグレーションを提供します。単独利用と Git Submodule による再利用ができます。

| DB_ENGINE | 状態 | 検証したイメージ |
| --- | --- | --- |
| `mariadb` | **実行検証済み** | MariaDB 13.1.2 `mariadb@sha256:396c449ce655b679f6abca2ecbcf7c2dfe1df233b3f22d83f2db17d5fcd1006c` |
| `mysql` | **実行検証済み** | MySQL 26.10.0 `mysql@sha256:144d9b5b956be348519c6f034d80eb62757c737a5b8991fb4e49bb941b28939d` |
| `postgres` | **実行検証済み** | PostgreSQL 19.0 `postgres@sha256:4ea94de574c17f0372722806c949757050fbb1cd7648410fe45d6bba275cc00e` |
| `sqlserver` | **実行検証済み（x64 Linux CI / Windows x64 WSL Containers）** | `mcr.microsoft.com/mssql/server:2022-CU27-GDR1-ubuntu-22.04`。既定の `:latest` は実行未検証 |

- 操作入口: [Task](https://taskfile.dev/)（`task db:*`）
- 実行環境: Docker Compose、または Windows のネイティブ WSL Containers（DB とマイグレーターをコンテナで実行）
- マイグレーター: [goose](https://github.com/pressly/goose) 公式コンテナ `ghcr.io/pressly/goose:v3.30.2`（SQL の Up/Down）

## 必要なツール

- Docker（Compose v2 以降。`include` を使う Submodule 利用には Compose 2.20 以降）、または後述の WSL Containers
- Go Task v3（Task 自体の利用に Go SDK は不要）
- SQL Server を使う場合: Microsoft がサポートする **x86-64 Linux ホスト**。arm64（Apple Silicon 等）はエミュレーションを含めサポート対象外

MariaDB / MySQL / PostgreSQL の検証環境: Docker 29.9.2 / Docker Compose v5.6.1 / Task 3.50.0 / macOS（arm64）。SQL Server は x64 Linux の GitHub Actions と、下記の Windows x64 環境で検証しています。

### Windows のネイティブ WSL Containers

MariaDB、MySQL、PostgreSQL、SQL Server を [Microsoft のネイティブ WSL Containers](https://learn.microsoft.com/ja-jp/windows/wsl/wsl-container) で起動できます。Windows 側の PATH に `wslc.exe`、Go Task v3、Python 3.10 以上（`python` コマンド）を用意し、単独利用の手順と同じ `task db:*` を実行します。Windows で両方の CLI を使える場合、自動選択は Docker Compose を優先します。ネイティブ WSL Containers を指定する場合は `.env` に `DB_BACKEND=wslc` を設定してください。

- `task db:image` で選択されたバックエンドとイメージを確認できます。レジストリから取得できない環境では、取得できる端末で用意したアーカイブを `wslc load -i <archive.tar>` で取り込み、`wslc image ls` に表示される名前を `DB_IMAGE`（DB）または `GOOSE_IMAGE`（goose）に指定できます。
- リソースの名前には `<COMPOSE_PROJECT_NAME>-<DB_ENGINE>`（プロジェクト名の既定値は `sample-db-employee`）が付きます。DB コンテナは `-db`、ネットワークは `-net`、データボリュームは `-data` です。別の用途や設定で使う場合はプロジェクト名を分け、同時に起動する場合は公開ポートも分けてください。
- SQL Server を使う場合は `DB_ENGINE=sqlserver` を指定し、使用許諾に同意する場合に利用者自身が `MSSQL_ACCEPT_EULA=Y` を設定します。`DB_PASSWORD` と `DB_ROOT_PASSWORD` に SQL Server の要件を満たすパスワードを設定してください。`task db:start` がヘルスチェック後に `sqlcmd` でアプリ用の DB、ログイン、ユーザーを準備します。Windows ARM64 と Docker Desktop の WSL 統合は未検証です。

2027-01-01 に Windows x64（`10.0.26300.10251`）、WSL / `wslc` `3.0.5.0`（カーネル `6.18.58.1-1`）、Go Task `3.54.0`、Python `3.13.18` で確認しました。チェックアウトは Windows の NTFS 上に置き、migration と seed を読み取り専用の `virtiofs`（`drvfs`）マウントで goose に渡しました。Docker Hub と GHCR からの直接取得はこの環境で TLS ハンドシェイクがタイムアウトしたため、上表の3 DB の digest と goose `v3.30.2` を Windows 側で取得し、`wslc load` で取り込みました。

MariaDB・MySQL・PostgreSQL では、6表の件数（100 / 9 / 107 / 24 / 168 / 1,154）、日本語の氏名・部署名・役職名、孤児参照0件、従業員・部署の CRUD、外部キーによる不正な追加・削除の拒否を確認しました。さらに unseed 後の全0件、seed の再投入、rollback 6回後の6表削除、再マイグレーションと再投入、停止・再起動後のデータ保持を確認しました。

#### SQL Server の実行検証

2027-01-01 に Windows x64 / `wslc` 3.0.5.0 で SQL Server 2022 CU27 GDR1 Developer Edition（`16.0.4305.5`）を `wslc` で直接実行しました。直接実行で検証したリポジトリの SHA は `bb0709736b093b4ca2eb7faef73626f493c7a470ad9727c70292afa009bc9991` です。

- 既存 CI と同じ固定イメージ `mcr.microsoft.com/mssql/server:2022-CU27-GDR1-ubuntu-22.04`（`sha256:cf8f0ab2ebe61feec2eed2629061a07d247f791c2a8ddda74a4ac9f06a291718`）を使用しました。`wslc pull` は TLS ハンドシェイクでタイムアウトしたため、Windows 側から取得したアーカイブを `wslc load` で取り込みました。
- 利用者本人の使用許諾への同意後、`wslc run` で専用の内部ネットワークと名前付きボリュームを使って起動しました。ホストへのポート公開なしで、別コンテナの `sqlcmd` から `employee-db:1433` に接続し、`compose/sqlserver-init.sql` で初期化しました。
- goose `v3.30.2` のコンテナから既存の `migrations/sqlserver/` と `seeds/sqlserver/` を実行し、6表・1,562件（100 / 9 / 107 / 24 / 168 / 1,154）、日本語の氏名・部署名・役職名、外部キー7件、孤児参照0件、不正な参照を持つ行の追加拒否を確認しました。
- 従業員・部署の CRUD と、所属履歴から参照されている場合の削除拒否を確認しました。バックアップを検証してから、unseed 後の全0件、再投入、6段階の rollback 後の対象表0件、再構築、再起動後の1,562件の保持まで確認しました。

2027-01-02 に同じ固定イメージを使い、`DB_BACKEND=wslc`、`DB_ENGINE=sqlserver` で共通の8タスクを検証しました。`MSSQL_ACCEPT_EULA` が未設定または `N` の場合、`db:start` はリソースを作成する前に終了しました。起動後はループバックの公開ポートへの接続、2回目の `db:start`、6表1,562件、日本語と外部キー違反の拒否を確認しました。`db:unseed` は seed 外の従業員・部署・所属履歴を保持し、`db:rollback` 6回の後に再構築できました。停止・再起動後も seed データは保持されました。

## 構成

```text
Taskfile.yml              単独利用の入口（.env を読み込み taskfiles/db.yml を include）
taskfiles/db.yml          共通タスク定義（Submodule 利用時はアプリ側から include）
compose/<engine>.yaml     DB別の Compose（employee-db / employee-db-migrate、sqlserver は employee-db-init も）
compose/sqlserver-init.sql  SQL Server のDB・ログイン・ユーザー作成（sqlcmd で実行）
migrations/<engine>/      スキーマ（goose SQL、履歴管理あり）
docs/                     共通ER図・テーブル別の詳細・DB別の実装差分
seeds/<engine>/           日本向け架空テストデータ（goose SQL、履歴管理なし。生成物）
scripts/generate_seed.py  元ダンプから seeds/ の4方言を再生成するスクリプト（保守者用）
.env.example              設定例（.env にコピーして使う。.env はコミットしない）
```

`<engine>` は `mariadb`、`mysql`、`postgres`、`sqlserver`。

## セットアップ（単独利用）

```sh
cp .env.example .env      # DB_ENGINE、DB_PASSWORD、DB_ROOT_PASSWORD を設定する
task db:start             # DB を起動し、ヘルスチェック成功まで待つ
task db:migrate           # スキーマを作成（6テーブル）
task db:seed              # 日本向け架空テストデータを投入（1,562行）
task db:status            # コンテナ状態・イメージ実体・マイグレーション履歴を確認
```

接続先（既定）: `127.0.0.1` の 3306（mariadb / mysql）、5432（postgres）、1433（sqlserver）。DB `employee`、ユーザー `employee`、パスワードは `.env` の `DB_PASSWORD`。

## `.env`

| 変数 | 既定値 | 説明 |
| --- | --- | --- |
| `DB_BACKEND` | `auto` | `compose` または `wslc`。自動選択では Windows で `wslc.exe` があり `docker compose version` が失敗する場合に `wslc` を使用 |
| `DB_ENGINE` | `mariadb` | DB 種別。`compose/<DB_ENGINE>.yaml`・`migrations/<DB_ENGINE>/`・`seeds/<DB_ENGINE>/` に対応。シェル環境変数で上書き可（例: `DB_ENGINE=postgres task db:start`） |
| `DB_IMAGE` | 選択DBの `:latest` | DB イメージ。未設定または空なら `mariadb:latest` / `mysql:latest` / `postgres:latest` / `mcr.microsoft.com/mssql/server:latest`。再現性が必要ならタグを固定する。選択DBと異なる製品のイメージを指定しないこと |
| `DB_NAME` / `DB_USER` | `employee` | DB 名・アプリ用ユーザー。sqlserver では英字またはアンダースコアで始まる英数字・アンダースコアで指定 |
| `DB_PASSWORD` | （必須） | アプリ用ユーザーのパスワード。postgres / sqlserver では接続URLに入るため `@ : / ? # % '` を含めない。sqlserver では `$(` を含めず、パスワード要件（8文字以上・3種類以上の文字種）を満たす |
| `DB_ROOT_PASSWORD` | mariadb / mysql / sqlserver で必須 | mariadb / mysql は root、sqlserver は SA のパスワード。postgres では未使用 |
| `DB_HOST_BIND` / `DB_PORT` | `127.0.0.1` / DB別 | ホスト側の公開先。`DB_PORT` が空なら 3306 / 5432 / 1433 |
| `MSSQL_ACCEPT_EULA` | （sqlserver で必須） | SQL Server の使用許諾に同意する場合に**利用者自身が** `Y` を設定する |
| `MSSQL_PID` | `Developer` | sqlserver のエディション。Developer は開発・テスト用途に限る |
| `GOOSE_IMAGE` | `ghcr.io/pressly/goose:v3.30.2` | マイグレーターのイメージ（通常は変更不要） |

新しい DB 製品は `.env` の変更だけでは使えません。その DB 用の Compose 設定・SQL・検証が必要です。

## 共通コマンド

| タスク | 内容 |
| --- | --- |
| `task db:start` | DB コンテナを起動（`--wait` でヘルスチェック成功まで待機）。sqlserver ではその後 `employee-db-init` でDB・ログイン・ユーザーを作成（冪等） |
| `task db:stop` | DB コンテナを停止（コンテナ・データボリュームは残る） |
| `task db:migrate` | 未適用のマイグレーションをすべて適用（`goose up`） |
| `task db:rollback` | 最後のマイグレーションを1つ戻す（`goose down`）。テーブルを DROP するため中のデータも消える |
| `task db:seed` | テストデータを投入（`goose -no-versioning up`）。投入対象の主キーが既にある場合は重複エラーになる |
| `task db:unseed` | seedに含まれる主キーの行だけを削除（確認あり。`--yes` で省略可）。アプリが追加した別の主キーの行は残る |
| `task db:status` | 起動中コンテナの状態、イメージ ID・digest、`goose status` を表示 |
| `task db:image` | 設定上のイメージ名を表示（Compose では `docker compose config --images` を使用） |

### イメージの確認

- `task db:image` は**設定値**（`.env` とシェル環境変数を展開した結果）を表示します。シェル環境変数は `.env` より優先されます（例: `DB_IMAGE=mariadb:11.4 task db:image`）。
- `task db:status` は**起動中コンテナの実体**（`Config.Image`、イメージ ID、RepoDigests）を表示します。`latest` を使っている場合はここで実体を特定してください。

### DBの切替とボリューム

DB製品ごとに別のボリュームを使います（`employee-db-data`＝mariadb、`employee-db-mysql-data`、`employee-db-postgres-data`、`employee-db-sqlserver-data`。実際の名前は `<Composeプロジェクト名>_` が前に付く）。`DB_ENGINE` を変えて `task db:start` すると、`employee-db` コンテナが選択DBのイメージで作り直され、別のボリュームを使います。前のDBのボリュームは流用も削除もされず、`DB_ENGINE` を戻すと元のデータが使えます。

## データ

6テーブルの関係と各列の意味は [データベース資料](docs/README.md) を参照してください。ER図とテーブルごとの説明は別ファイルです。

テーブル構成は元 DDL と同じ6テーブル（employees、departments、dept_emp、dept_manager、titles、salaries）です。カラム名・NULL 可否・主キー列・インデックス名・外部キー（制約名と、`dept_emp` の同一内容の2本を含む）は全DBで元 DDL に揃えています。DB別の差分:

| DB | 元 DDL からの変更 |
| --- | --- |
| mariadb | 文字セット・照合順序を utf8mb4 / utf8mb4_unicode_ci に変更 |
| mysql | mariadb と同じ DDL。MySQL は `int(11)` を `int` と表示し、未指定の外部キー動作を `NO ACTION`（InnoDB では RESTRICT と同じ動作）と表示する |
| postgres | `int(11)`→`integer`、`enum('M','F')`→`char(1)`＋CHECK（`employees_gender_check`）、インデックスは `CREATE INDEX`（同名）。主キー制約名は既定の `<table>_pkey`。DB は UTF8・照合順序はイメージ既定（検証時 `en_US.utf8`、大文字小文字を区別） |
| sqlserver | `int(11)`→`int`、文字列（varchar）→`nvarchar`（同じ長さ）、`enum`→`char(1)`＋CHECK、インデックスは `CREATE INDEX`（同名）、主キー制約名 `<table>_pkey`。DB の照合順序はサーバー既定（未検証） |

テストデータは元ダンプから以下の規則で生成した架空データで、全DBで同じ値です（詳細と元 DDL との差分は [NOTICE.md](NOTICE.md)）。

- 部署管理者24人＋emp_no 昇順の他76人、計100人とその全履歴（計1,562行）
- 氏名: 架空の日本人名（漢字・ひらがな）。実在人物との一致を意図しない
- 部署名・役職名: 日本語化（例: Development→開発部、Senior Engineer→シニアエンジニア、Manager→部長）
- 給与: 元の値×100、**年額・日本円**として扱う
- 日付: +24年シフト（`9999-01-01` は「現在も継続中」を表す元データの値で、そのまま維持）
- emp_no・dept_no は元の値。AUTO_INCREMENT はない（採番方式は共通仕様で未決定）

seed の方言差: mariadb / mysql は同一内容。postgres は識別子を `"..."` で囲む。sqlserver は文字列を `N'...'`、INSERT を1文1,000行以内に分割し、主キー限定の削除を `DELETE ... JOIN (VALUES ...)` で行う。

### seeds の再生成（保守者のみ）

利用者は再生成不要です。元ダンプ（Git には含めない）を手元に用意し、Python 3（標準ライブラリのみ）で実行します。スクリプトは元ダンプの SHA-256 を検証し、同じ入力から常に同じ SQL を4方言分（`seeds/mariadb|mysql|postgres|sqlserver/`）出力します。

```sh
python3 -I scripts/generate_seed.py --dump /path/to/dump-employee-202612041551.sql
```

## Git Submodule での利用

`sample-db-employee` は配置先の例で、ディレクトリ名は任意です（例: `vendor/people-database`）。別名で追加した場合は、下記のComposeとTaskfileの両方で、その配置先に合わせてパスを変更してください。

親と Submodule の Git オブジェクト形式を揃えてください。SHA-256 のチェックアウトを追加する場合、新規の親リポジトリは `git init --object-format=sha256` で作成できます。現在の形式は `git rev-parse --show-object-format` で確認できます。

```sh
git submodule add <this-repo-url> sample-db-employee
```

アプリ側 `compose.yaml` で選択DBの Compose 設定を include します（相対パスは include 先ファイル基準で解決されます）。include パスには `.env` の `DB_ENGINE` を展開できます。

```yaml
name: my-app
include:
  - sample-db-employee/compose/${DB_ENGINE:-mariadb}.yaml
services:
  app:
    # ...
    depends_on:
      employee-db:
        condition: service_healthy
```

アプリ側 `Taskfile.yml` で `.env` を読み込み、共通タスクを include します。`DB_COMPOSE_FILE` にアプリ側の `compose.yaml` を渡すと、タスクがアプリと同じ Compose プロジェクトの DB を操作します。

```yaml
version: '3'
dotenv: ['.env']   # include された Taskfile では dotenv が使えないため、呼び出し元で読み込む
includes:
  db:
    taskfile: ./sample-db-employee/taskfiles/db.yml
    vars:
      DB_COMPOSE_FILE: '{{.ROOT_DIR}}/compose.yaml'
```

アプリ側 `.env` に `.env.example` と同じ変数を設定し、`task db:start`、`task db:migrate`、`task db:seed` を実行します。アプリコンテナからはホスト名 `employee-db`、ポート 3306（mariadb / mysql）・5432（postgres）・1433（sqlserver）で接続できます。

アプリ固有のテーブルは各アプリのマイグレーションで管理し、共通6テーブルの作成・変更・初期データ投入をアプリ側で重複して行わないでください。

### ネイティブ WSL Containers の親プロジェクト

親の Taskfile で `dotenv: ['.env']` を指定し、`taskfiles/db.yml` を実際の Submodule のパスから include します。ネイティブ WSL Containers では Compose include が使えないため、Taskfile の `DB_COMPOSE_FILE` は指定せず、親の `.env` で `DB_BACKEND=wslc` と親固有の `COMPOSE_PROJECT_NAME` を設定します。親側のアプリコンテナを `wslc run --network <project>-<engine>-net ...` で同じネットワークに参加させると、`employee-db` と DB ごとのコンテナ内ポートで接続できます。

2027-01-01 に `vendor/people database` に配置した Submodule で、親の Taskfile から PostgreSQL を起動し、別コンテナから従業員100件・給与履歴1,154件を確認しました。同じ親の Compose include は Compose v5.8.1 の `config` で、SQL のマウント元とアプリの依存先を確認しました。

## 初期化・復旧

- データだけ入れ直す: `task db:unseed` → `task db:seed`。seedと同じ主キーの行は変更済みでも削除対象。
- `db:unseed` は6ファイルを逆順（salaries → … → employees）に削除し、**全体として1つの原子的操作ではありません**。アプリの行がseedの行を外部キーで参照していると、その表の削除で失敗し、それより前の表のseed行だけが消えた状態で止まります（実測: employees で拒否され、履歴4表と departments のseed行は削除済み）。参照している行を削除・変更してから `task db:unseed` を再実行すれば完了します（既に消えた行の削除は0件として成功）。
- スキーマを作り直す: `task db:unseed` → `task db:rollback` を6回（version 0 で更に実行すると `no current version found` で失敗する） → `task db:migrate` → `task db:seed`
- DB 全体を消去（**単独利用の開発用 DB のみ**）: `docker compose --env-file .env -f compose/<engine>.yaml down -v` でコンテナとそのDBのボリュームを削除し、セットアップからやり直す。アプリ固有のテーブルが同じ DB にある場合は実行しないこと。共通タスクには全消去を用意していません。
- MariaDB / MySQL の DDL は暗黙に commit されるため、マイグレーションが途中で失敗した場合にトランザクションだけで元に戻るとは限りません。`task db:status` で適用状態を確認してから対処してください。

## 検証結果（2026-12-06）

各DBとも、隔離した使い捨ての Compose プロジェクト（空のボリューム）で同じシナリオを実行した（mariadb / mysql / postgres）。

- `db:start → db:migrate → db:seed → db:status` が成功。件数は全DBで employees 100、departments 9、dept_emp 107、dept_manager 24、titles 168、salaries 1,154。孤児参照0、期間の逆転0、給与期間の重複0、現任部署管理者9、給与合計（÷100）75,022,011、`9999-01-01` の行258、日本語の氏名・部署名・役職名の一致を確認。
- seed外の行（部署1・従業員1と履歴3）とseed従業員を参照する役職1行を追加して `db:unseed`: employees の削除が外部キーで拒否され、上記の部分削除状態になることを確認。参照行を削除して再実行すると完了し、seed外の5行が残ることを確認。続けて再seed、二重投入時の主キー重複エラー（件数不変）を確認。
- `db:unseed` → `db:rollback` ×6 でユーザーテーブル0 → `db:migrate` → `db:seed` で再構築できることを確認。
- スキーマ: mariadb / mysql は `information_schema`、postgres は `pg_constraint`・`pg_indexes`・`information_schema` で、列定義・NULL 可否・主キー・インデックス・外部キー7件を元資料と照合。postgres では CHECK による `gender` の不正値拒否、コンテナ再作成後のデータ保持（`PGDATA=/var/lib/postgresql/19/docker`）も確認。
- seeds を逆変換（給与÷100、日付−24年、名称を英語へ）し、元ダンプの該当行と全件一致（mariadb）。4方言の seed が同一データであることを照合。
- Submodule 利用: 一時ディレクトリで `git submodule add` した呼び出し元で、`${DB_ENGINE}` を展開する Compose include と Taskfile include により、同一プロジェクトの DB へ mariadb → mysql → postgres の順に start/migrate/seed し、アプリコンテナから `employee-db` へ接続できることを確認。切替後に mariadb へ戻してデータが残っていること、DB別のボリュームが別々に作られることを確認。
- Submodule の別名配置: 一時コピーを `vendor/people-database` として追加し、親アプリの `.env` で `DB_ENGINE=mysql` を指定。親アプリの `task db:start/migrate/seed/status` で6表作成・従業員100件・給与履歴1,154件を確認。別名配置では `task db:image` のDB種別表示が `.env` と一致しない問題が見つかり、`taskfiles/db.yml` を修正して再確認した。
- sqlserver（**2026-12-07、GitHub Actions `ubuntu-24.04` / x64 Linux**）: [実行ログ](https://github.com/OmVill0716/sample-db-employee/actions/runs/47740342597)で SQL Server 2022 CU27 GDR1 の起動と `employee-db-init`、migration 6件、seed 6件、6表の件数（100 / 9 / 107 / 24 / 168 / 1,154）、unseed 後の6表0件、rollback 6件、6表の削除を確認。隔離された使い捨ての Compose プロジェクトで実行。
- 未検証: SQL Server の既定イメージ `:latest`、postgres 17 以前のイメージ（ボリュームの位置が異なる）、Windows ホストでの Docker Compose を使った DB 実行。Apple Silicon Mac 上の SQL Server はサポート対象外であり、実行未検証。

SQL Server の実行検証用に [GitHub Actions](.github/workflows/sqlserver.yml) を用意しています。リポジトリ管理者が SQL Server の EULA に同意した場合のみ、Actions のリポジトリ変数 `MSSQL_ACCEPT_EULA` を `Y` に設定してください。未設定ではジョブをスキップします。ジョブは x64 Linux の使い捨てランナーで SQL Server 2022 CU27 GDR1 を起動し、migration、seed 件数、unseed、6段階の rollback を確認します。

MariaDB / MySQL / PostgreSQL も [DB lifecycle workflow](.github/workflows/db-lifecycle.yml) の3ジョブで継続検証します。[初回の3ジョブ](https://github.com/OmVill0716/sample-db-employee/actions/runs/47743301458)と [Task導入変更後のSQL Serverジョブ](https://github.com/OmVill0716/sample-db-employee/actions/runs/47743301306)は、いずれも `ubuntu-24.04`（x64 Linux）で成功しました。各ジョブは上表の digest または SQL Server の固定タグを使用し、migration 6件、seed 6件と件数、unseed 後の0件、rollback 6件と6表の削除を確認します。ジョブ上限は各5分。CI の Task 3.55.0 は公式リリースのバイナリを SHA-256 照合して導入します。利用者の `DB_IMAGE` 既定値 `:latest` は変更しません。

## ライセンス・出典

- 原典由来のスキーマ・データおよび改変物（`migrations/`、`seeds/`）: CC BY-SA 3.0 Unported
- 独立した自作コード・ドキュメント（Taskfile、Compose、`compose/sqlserver-init.sql`、スクリプト等）: MIT

詳細は [LICENSE](LICENSE) と [NOTICE.md](NOTICE.md) を参照してください。

- データセット: CTU Relational Dataset Repository — Employee（by Jan Motl）。取得元: https://relational.fel.cvut.cz/dataset/Employee （2026-12-04 取得）
- 原典: Employees Sample Database（https://github.com/datacharmer/test_db）。Copyright (C) 2007,2008, MySQL AB。元データ: Fusheng Wang / Carlo Zaniolo、スキーマ: Giuseppe Maxia、変換: Patrick Crews
- ライセンス: CC BY-SA 3.0 Unported（https://creativecommons.org/licenses/by-sa/3.0/）
- 改変内容: 文字セット変更、DB別の型・構文への移植、100人の抽出、架空の日本人名、部署名・役職名の日本語化、給与×100、日付+24年（[NOTICE.md](NOTICE.md)）
- 引用: Jan Motl and Oliver Schulte, The CTU Prague Relational Learning Repository (2024), https://arxiv.org/abs/1511.03086

架空データです。実在の人物・団体とは関係ありません。
