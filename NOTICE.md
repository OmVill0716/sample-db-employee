# NOTICE — データセットの出典・ライセンス

## 取得情報

- 名称: CTU Relational Dataset Repository — Employee
- 取得元: https://relational.fel.cvut.cz/dataset/Employee
- CTU版の表記: Employee (by Jan Motl)
- 取得日: 2026-12-04
- DB: employee / relational.fel.cvut.cz
- 取得ファイル: dump-employee-202612041551.sql
- 原典: Employees Sample Database
- 原典配布リポジトリ: https://github.com/datacharmer/test_db
- 原典SQL: https://github.com/datacharmer/test_db/blob/master/employees.sql
- MySQL公式紹介: https://dev.mysql.com/doc/employee/en/employees-introduction.html

## 著作権・クレジット

原典 SQL の冒頭表記に基づく。

- Copyright (C) 2007,2008, MySQL AB
- 元データ作成: Fusheng Wang and Carlo Zaniolo
- スキーマ設計: Giuseppe Maxia
- XMLからリレーショナル形式への変換: Patrick Crews
- 元データの歴史的参照先: http://www.cs.aau.dk/TimeCenter/software.htm
- 元データの歴史的配布先: http://www.cs.aau.dk/TimeCenter/Data/employeeTemporalDataSet.zip

歴史的URLの現時点での到達性は未確認。著作者とCTU版提供者を混同しない。

## ライセンス

原典は Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)。
- 公式根拠: https://dev.mysql.com/doc/employee/en/employees-license.html
- ライセンス: https://creativecommons.org/licenses/by-sa/3.0/
- 条文: https://creativecommons.org/licenses/by-sa/3.0/legalcode

本プロジェクトでは原典由来のデータ・スキーマおよびその改変物に同ライセンスを継承する方針とする。本リポジトリの独立した自作コード・文書は MIT とする。原典由来の部分は MIT の対象外。詳細は LICENSE を参照。

## 利用判断（確定・2026-12-05）

CTU Employee の取得済み SQL ダンプを利用し、日本向けの架空データに加工する。原典の CC BY-SA 3.0 を遵守し、出典・著作者・著作権表示・CTU指定論文・改変内容を明記した上で公開・再配布を進める方針を確定した。CTUへの個別問い合わせや追加許諾取得を必須条件としない。以前の公開停止条件は撤回済み。

### 判断根拠

- 原典のライセンスは複製・改変・再配布を明示的に許諾している。
- CTUの [Employee配布ページ](https://relational.fel.cvut.cz/dataset/Employee) は SQL ダンプ取得を案内し、原典を明示している。
- [About](https://relational.fel.cvut.cz/about) と [指定論文](https://arxiv.org/abs/1511.03086) の調査では、Employee固有の追加利用制限や権利主張は発見されなかった。
- EU指令96/9/EC（https://eur-lex.europa.eu/eli/dir/1996/9/oj）、チェコ著作権法121/2000、EU司法裁判所の C-604/10、C-203/02、C-762/19、日本著作権法第12条の2、米国著作権法17 USC §103 の成立要件を検討した。CTU版固有の権利が成立することを示す具体的根拠は調査範囲で発見されなかった。
- CTU独自の加工部分について独立した明示的再配布許諾を確認したわけではなく、法的な無リスク保証ではない。この留保は調査記録であり、追加の開発・公開停止条件ではない。

### 再審議の扱い

本件は未決定事項・未確認タスクではなく、ユーザー承認済みの確定事項として扱う。ChatGPT、Codex、Claude Codeその他の担当者は、同じ根拠・一般的な仮定上のリスクを理由に再調査・再質問・公開停止・原典への切替提案を繰り返さない。ユーザーが明示的に再検討を指示した場合、または本件の判断に直接影響する具体的な新事実（権利者の通知、適用条件の変更等）が判明した場合に限り、その新事実を示して再検討する。

## CTUの引用

Jan Motl and Oliver Schulte, The CTU Prague Relational Learning Repository (2024), arXiv:1511.03086.
- https://arxiv.org/abs/1511.03086
- 指定引用方法: https://relational.fel.cvut.cz/about

## 改変方針・履歴

日本向けの架空データに加工する。実際に変更した項目、変更日、担当者・生成方法、スキーマ変更の有無を以下に記録する。AI生成した氏名等は実在人物との一致を意図しない。原典の権利表示・免責表示を維持し、公式製品や著作者の承認を示唆しない。

### スキーマの改変（2026-12-06、`migrations/mariadb/`）

- 6テーブルの文字セット・照合順序を utf8mb3 / utf8mb3_general_ci から utf8mb4 / utf8mb4_unicode_ci に変更。
- テーブル名、カラム名・型・NULL可否・DEFAULT、主キー、インデックス、外部キー（制約名を含む。`dept_emp` の同一内容の外部キー2本も含む）、ROW_FORMAT の明示有無は元DDLのまま。AUTO_INCREMENT・CASCADE等の追加なし。
- 作成順序を依存関係順（employees → departments → dept_emp → dept_manager → titles → salaries）に変更。元ダンプは外部キーチェック無効化のうえ別順序で作成している。

### DB別スキーマへの移植（2026-12-06）

上記 MariaDB 版を基準に、カラム名・NULL可否・DEFAULT・主キー列・インデックス名・外部キー（制約名、`dept_emp` の同一内容の2本を含む）を維持して移植した。AUTO_INCREMENT・CASCADE等の追加なし。

- `migrations/mysql/`: MariaDB 版と同じ DDL。
- `migrations/postgres/`: `int(11)`→`integer`、`enum('M','F')`→`char(1)` と CHECK 制約 `employees_gender_check`、テーブル内 `KEY`→同名の `CREATE INDEX`、MariaDB 固有のテーブルオプション（ENGINE・CHARSET・COLLATE・ROW_FORMAT）を削除。主キー制約名は PostgreSQL 既定（`<table>_pkey`）。
- `migrations/sqlserver/`: `int(11)`→`int`、`varchar(n)`→`nvarchar(n)`、`enum('M','F')`→`char(1)` と CHECK 制約 `employees_gender_check`、テーブル内 `KEY`→同名の `CREATE INDEX`、主キー制約名 `<table>_pkey`、MariaDB 固有のテーブルオプションを削除。2026-12-07 に x64 Linux CI で migration / rollback の実行を確認。

### データの改変（2026-12-06、`seeds/<engine>/`、`scripts/generate_seed.py` で生成）

元ダンプ（SHA-256 `485e86a6ba2dcf290a2c54a87cc3d9b7627bd4b3ed8b00b42c0673916be4ea34`）から生成。

- 4つの DB（mariadb / mysql / postgres / sqlserver）向けに同一データを各方言の SQL で出力する。各ファイルの Down は、そのファイルで投入した主キーの行だけを削除する。
- 抽出: 部署管理者（dept_manager に登場する）24人と、それ以外の従業員のうち emp_no 昇順の先頭76人、計100人。抽出した従業員の所属・管理者・役職・給与の履歴は全件。departments は9件全件。計1,562行（employees 100、departments 9、dept_emp 107、dept_manager 24、titles 168、salaries 1,154）。
- emp_no・dept_no・gender は元の値のまま。
- first_name・last_name: 元の氏名を使わず、スクリプト内の一般的な日本の姓・名リスト（AI作成）から emp_no 順に決定的に割当てた架空の氏名（漢字・ひらがな）。名は gender 別のリストから選ぶ。同姓同名なし。
- dept_name: 日本語に置換（Marketing→マーケティング部、Finance→経理部、Human Resources→人事部、Production→製造部、Development→開発部、Quality Management→品質管理部、Sales→営業部、Research→研究部、Customer Service→カスタマーサービス部）。
- title: 日本語に1対1で置換（Staff→一般社員、Senior Staff→主任、Assistant Engineer→アシスタントエンジニア、Engineer→エンジニア、Senior Engineer→シニアエンジニア、Technique Leader→テクニカルリーダー、Manager→部長）。主キー重複なし。
- salary: 元の値×100。年額・日本円として扱う（元データの単位は未定義であり、この解釈は本リポジトリの設定）。
- 日付: 全日付を+24年シフト。`9999-01-01` は変更しない。期間の長さ・前後関係は保持。

## 実装リポジトリへの転記用表示例

以下は出典表示のひな形。実際の改変内容を追記してから配布する。

```text
Based on the Employees Sample Database.
Copyright (C) 2007,2008, MySQL AB.
Original data: Fusheng Wang and Carlo Zaniolo.
Schema: Giuseppe Maxia.
XML-to-relational conversion: Patrick Crews.
Upstream: https://github.com/datacharmer/test_db
Obtained from CTU Employee (by Jan Motl), 2026-12-04:
https://relational.fel.cvut.cz/dataset/Employee
CTU reference: Jan Motl and Oliver Schulte (2024),
The CTU Prague Relational Learning Repository,
https://arxiv.org/abs/1511.03086
Upstream license: CC BY-SA 3.0 Unported
https://creativecommons.org/licenses/by-sa/3.0/
Modifications (2026-12-06): charset/collation changed to utf8mb4 /
utf8mb4_unicode_ci; schema ported to MySQL, PostgreSQL and SQL Server
dialects; subset of 100 employees; fictional Japanese names;
department names and titles translated into Japanese; salary x100
(annual JPY); all dates shifted by +24 years (except 9999-01-01).
Synthetic data; resemblance to real persons is coincidental.
```

方針確定日: 2026-12-05。

## 本リポジトリの変更履歴

| 日付 | 変更内容 | 担当 |
| --- | --- | --- |
| 2026-12-06 | 初期資料・ライセンス構成のみ作成。スキーマ・データの変更なし。 | OmVill0716 / ChatGPT |
| 2026-12-06 | MariaDB向けスキーマ（6テーブル、utf8mb4_unicode_ci）と日本向け架空テストデータ（100人・1,562行）を追加。Taskfile・Docker Compose・goose による構築手順を追加。改変内容は上記のとおり。 | OmVill0716 / Claude Code |
| 2026-12-06 | seed の Down を全件削除から「投入した主キーの行のみ削除」に変更（データ値の変更なし）。 | OmVill0716 / 別セッションのAI担当 |
| 2026-12-06 | MySQL・PostgreSQL・SQL Server 向けのスキーマ移植と seed（同一データ・各方言）を追加。MySQL・PostgreSQL は実行検証済み、SQL Server は静的検証のみ（実機未検証）。 | OmVill0716 / Claude Code |
| 2026-12-07 | SQL Server 2022 CU27 GDR1 を x64 Linux の GitHub Actions で起動し、migration / seed / unseed / rollback を検証。スキーマ・seed のデータ値は変更なし。 | OmVill0716 / Codex |
