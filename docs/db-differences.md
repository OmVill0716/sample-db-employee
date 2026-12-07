# DB別の物理実装

[データベース資料の目次](README.md) · [ER図](er-diagram.md)

以下は論理スキーマを各DBで実装する際の差分です。実行時の定義は [`migrations/<engine>/`](../migrations/) を参照してください。

| 論理要素 | MariaDB / MySQL | PostgreSQL | SQL Server |
| --- | --- | --- | --- |
| 整数 | `int(11)`（MySQLの表示は `int`） | `integer` | `int` |
| 可変長文字列 | `varchar(n)` | `varchar(n)` | `nvarchar(n)` |
| `gender` の値制約 | `enum('M','F')` | `char(1)` + `CHECK` | `char(1)` + `CHECK` |
| インデックス | テーブル定義内の `KEY` | `CREATE INDEX` | `CREATE INDEX` |
| 主キー制約名 | 明示しない | 既定の `<table>_pkey` | `<table>_pkey` を明示 |
| 文字セット・照合順序 | `utf8mb4` / `utf8mb4_unicode_ci` | DBのUTF8・イメージ既定の照合順序 | サーバー既定の照合順序（実際の値は未検証） |

固定長文字列は各DBで `char(4)`、日付は `date` です。DB固有のテーブルオプション、制約名、インデックス名はmigrationを参照してください。[READMEのDB別差分](../README.md#データ)にも要約があります。

この比較は [Employees Sample Database](https://github.com/datacharmer/test_db) のスキーマを基にした各DBの移植に関する資料です。Copyright (C) 2007,2008, MySQL AB。改変内容・CC BY-SA 3.0 の表示は [NOTICE.md](../NOTICE.md) を参照してください。
