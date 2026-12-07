# dept_manager — 部署管理者履歴

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

部署の管理者とその担当期間を保持します。主キーは (`emp_no`, `dept_no`) です。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `dept_no` | 固定長文字列(4) | PK, FK → `departments.dept_no` | 部署番号 |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `from_date` | 日付 | | 管理開始日 |
| `to_date` | 日付 | | 管理終了日 |

全列が `NOT NULL` です。列の記載順と主キー列の順序は異なります。`dept_manager_dept_no`、`dept_manager_emp_no` のインデックスがあります。seedの `9999-01-01` は継続中を表します。実際のDDL: [MariaDB版](../../migrations/mariadb/00004_create_dept_manager.sql)。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
