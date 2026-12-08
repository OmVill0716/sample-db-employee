# データベース資料

6テーブルに共通する論理構造を、ER図とテーブルごとの資料に分けて記載しています。型名は説明用です。実行時の定義は [`migrations/<engine>/`](../migrations/) の goose SQL が正本です。

- [ER図](er-diagram.md)
- [employees — 従業員](tables/employees.md)
- [departments — 部署](tables/departments.md)
- [dept_emp — 所属履歴](tables/dept_emp.md)
- [dept_manager — 部署管理者履歴](tables/dept_manager.md)
- [titles — 役職履歴](tables/titles.md)
- [salaries — 給与履歴](tables/salaries.md)
- [DB別の物理実装](db-differences.md)

各テーブルの `PK` は主キー、`FK` は外部キーです。特記のない列は `NOT NULL`。自動採番はありません。履歴の `from_date` と `to_date` は期間の開始日・終了日で、seedでは `9999-01-01` を継続中の終了日として使用します。

スキーマは [Employees Sample Database](https://github.com/datacharmer/test_db) に由来します。Copyright (C) 2007,2008, MySQL AB。取得元、改変内容、ライセンス（CC BY-SA 3.0）は [NOTICE.md](../NOTICE.md) を参照してください。原典由来の構造・図は CC BY-SA 3.0 の対象です。
