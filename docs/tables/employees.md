# employees — 従業員

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

従業員の基本情報を保持します。主キーは `emp_no` です。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK | 従業員番号 |
| `birth_date` | 日付 | | 生年月日 |
| `first_name` | 文字列(14) | | 名 |
| `last_name` | 文字列(16) | | 姓 |
| `gender` | `M` / `F` | | 性別コード |
| `hire_date` | 日付 | | 入社日 |

全列が `NOT NULL` です。`gender` の物理型はDBごとに異なります。実際のDDL: [MariaDB版](../../migrations/mariadb/00001_create_employees.sql)。他のDBは [`migrations/`](../../migrations/) の各ディレクトリを参照してください。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
