# salaries — 給与履歴

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

従業員の給与と適用期間を保持します。主キーは (`emp_no`, `from_date`) です。このリポジトリのseedでは給与を年額・日本円として扱います。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `salary` | 整数 | | 年額給与（日本円） |
| `from_date` | 日付 | PK | 給与適用開始日 |
| `to_date` | 日付 | | 給与適用終了日 |

全列が `NOT NULL` です。`salaries_emp_no` インデックスがあります。seedの `9999-01-01` は継続中を表します。実際のDDL: [MariaDB版](../../migrations/mariadb/00006_create_salaries.sql)。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
