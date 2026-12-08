# titles — 役職履歴

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

従業員の役職とその期間を保持します。主キーは (`emp_no`, `title`, `from_date`) です。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `title` | 文字列(50) | PK | 役職名 |
| `from_date` | 日付 | PK | 役職開始日 |
| `to_date` | 日付、NULL可 | | 役職終了日 |

`to_date` 以外は `NOT NULL` です。`titles_emp_no` インデックスがあります。実際のDDL: [MariaDB版](../../migrations/mariadb/00005_create_titles.sql)。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
