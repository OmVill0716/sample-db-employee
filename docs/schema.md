# データベース構造

この文書は6テーブルに共通する**論理スキーマ**を示します。型名は理解のための共通表記であり、この文書の記述をそのまま実行するものではありません。実行時の定義は [`migrations/<engine>/`](../migrations/) の goose SQL が正本です。

スキーマは [Employees Sample Database](https://github.com/datacharmer/test_db) に由来します。Copyright (C) 2007,2008, MySQL AB。取得元、改変内容、ライセンス（CC BY-SA 3.0）は [NOTICE.md](../NOTICE.md) を参照してください。この文書の原典由来の構造・図は CC BY-SA 3.0 の対象です。

## ER図

```mermaid
erDiagram
    employees ||--o{ dept_emp : "所属履歴"
    departments ||--o{ dept_emp : "所属履歴"
    employees ||--o{ dept_manager : "管理履歴"
    departments ||--o{ dept_manager : "管理履歴"
    employees ||--o{ titles : "役職履歴"
    employees ||--o{ salaries : "給与履歴"

    employees {
        integer emp_no PK
        date birth_date
        varchar_14 first_name
        varchar_16 last_name
        gender_M_F gender
        date hire_date
    }
    departments {
        char_4 dept_no PK
        varchar_40 dept_name
    }
    dept_emp {
        integer emp_no PK, FK
        char_4 dept_no PK, FK
        date from_date
        date to_date
    }
    dept_manager {
        char_4 dept_no PK, FK
        integer emp_no PK, FK
        date from_date
        date to_date
    }
    titles {
        integer emp_no PK, FK
        varchar_50 title PK
        date from_date PK
        date to_date
    }
    salaries {
        integer emp_no PK, FK
        integer salary
        date from_date PK
        date to_date
    }
```

図中の `varchar_14` などは長さを表す記号です。`gender_M_F` は `M` または `F` の値を表します。関係線は論理的な参照を1本ずつ描いています。実DDLには `dept_emp.dept_no` から `departments.dept_no` への同内容の外部キーが2本あります。

## テーブル詳細

`PK` は主キー、`FK` は外部キーです。特記のない列はすべて `NOT NULL`。自動採番はありません。`from_date` と `to_date` は履歴の開始日と終了日で、seedでは `9999-01-01` を継続中の終了日として使用します。

### employees — 従業員

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK | 従業員番号 |
| `birth_date` | 日付 | | 生年月日 |
| `first_name` | 文字列(14) | | 名 |
| `last_name` | 文字列(16) | | 姓 |
| `gender` | `M` / `F` | | 性別コード |
| `hire_date` | 日付 | | 入社日 |

### departments — 部署

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `dept_no` | 固定長文字列(4) | PK | 部署番号 |
| `dept_name` | 文字列(40) | | 部署名 |

### dept_emp — 所属履歴

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `dept_no` | 固定長文字列(4) | PK, FK → `departments.dept_no` | 部署番号 |
| `from_date` | 日付 | | 所属開始日 |
| `to_date` | 日付 | | 所属終了日 |

主キーは (`emp_no`, `dept_no`)。同一従業員・部署の組み合わせは1行のみです。`dept_no` の外部キーは実DDLでは同じ参照先で2本あります。

### dept_manager — 部署管理者履歴

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `dept_no` | 固定長文字列(4) | PK, FK → `departments.dept_no` | 部署番号 |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `from_date` | 日付 | | 管理開始日 |
| `to_date` | 日付 | | 管理終了日 |

主キーは (`emp_no`, `dept_no`)。列の記載順とは異なります。

### titles — 役職履歴

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `title` | 文字列(50) | PK | 役職名 |
| `from_date` | 日付 | PK | 役職開始日 |
| `to_date` | 日付、NULL可 | | 役職終了日 |

主キーは (`emp_no`, `title`, `from_date`)。

### salaries — 給与履歴

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `salary` | 整数 | | 年額給与（日本円） |
| `from_date` | 日付 | PK | 給与適用開始日 |
| `to_date` | 日付 | | 給与適用終了日 |

主キーは (`emp_no`, `from_date`)。

## DB別の物理実装

| 論理要素 | MariaDB / MySQL | PostgreSQL | SQL Server |
| --- | --- | --- | --- |
| 整数 | `int(11)`（MySQLの表示は `int`） | `integer` | `int` |
| 可変長文字列 | `varchar(n)` | `varchar(n)` | `nvarchar(n)` |
| `gender` の値制約 | `enum('M','F')` | `char(1)` + `CHECK` | `char(1)` + `CHECK` |
| インデックス | テーブル定義内の `KEY` | `CREATE INDEX` | `CREATE INDEX` |
| 主キー制約名 | 明示しない | 既定の `<table>_pkey` | `<table>_pkey` を明示 |
| 文字セット・照合順序 | `utf8mb4` / `utf8mb4_unicode_ci` | DBのUTF8・イメージ既定の照合順序 | サーバー既定の照合順序（実際の値は未検証） |

固定長文字列は各DBで `char(4)`、日付は `date` です。DB固有のテーブルオプションと完全な制約名・インデックス名は各DBのmigrationを参照してください。[READMEのDB別差分](../README.md#データ)にも要約があります。
