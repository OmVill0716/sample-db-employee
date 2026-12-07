# dept_emp — 所属履歴

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

従業員と部署の所属期間を保持します。主キーは (`emp_no`, `dept_no`) で、同じ組み合わせは1行のみです。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `emp_no` | 整数 | PK, FK → `employees.emp_no` | 従業員番号 |
| `dept_no` | 固定長文字列(4) | PK, FK → `departments.dept_no` | 部署番号 |
| `from_date` | 日付 | | 所属開始日 |
| `to_date` | 日付 | | 所属終了日 |

全列が `NOT NULL` です。`dept_no` には同内容の外部キーが2本（`dept_emp_ibfk_2`、`dept_emp_ibfk_3`）あります。`dept_emp_dept_no`、`dept_emp_emp_no` のインデックスがあります。seedの `9999-01-01` は継続中を表します。実際のDDL: [MariaDB版](../../migrations/mariadb/00003_create_dept_emp.sql)。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
