# departments — 部署

[データベース資料の目次](../README.md) · [ER図](../er-diagram.md) · [DB別の物理実装](../db-differences.md)

部署の基本情報を保持します。主キーは `dept_no` です。

| 列 | 論理型 | キー | 内容 |
| --- | --- | --- | --- |
| `dept_no` | 固定長文字列(4) | PK | 部署番号 |
| `dept_name` | 文字列(40) | | 部署名 |

全列が `NOT NULL` です。`dept_name` には `departments_dept_name` インデックスがあります。実際のDDL: [MariaDB版](../../migrations/mariadb/00002_create_departments.sql)。

原典由来の構造です。Copyright (C) 2007,2008, MySQL AB。出典・CC BY-SA 3.0・改変内容は [NOTICE.md](../../NOTICE.md) を参照してください。
