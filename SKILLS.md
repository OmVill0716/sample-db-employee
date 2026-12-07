# 共通DBの作業スキル

このファイルは、Codex と Claude Code で共用するDB作業手順の正本。常時適用する原則とライセンス方針は [AGENTS.md](AGENTS.md)、利用方法と実測結果は [README.md](README.md) を参照する。

## 対象

このリポジトリの Docker Compose、Taskfile、goose migration、100人分のseed、Git Submoduleからの利用を変更・検証するときに使う。アプリ固有のCRUDや業務機能は対象外。

## 作業手順

1. `git status --short` と関係ファイルを確認し、既存の未コミット変更を保持する。DB操作では `.env` の設定、Composeプロジェクト名、起動中のDB、使用する権限を確認する。認証情報を出力・コミットしない。
2. DB製品は `DB_ENGINE` で選び、`task db:image` と `docker compose --profile tools config --quiet` で設定を確かめる。起動済みイメージの実体は `task db:status` で確認する。利用者が `DB_IMAGE` を省略した場合の既定は製品別の `:latest`。
3. 空の隔離DBで `task db:start` → `task db:migrate` → `task db:seed` → `task db:status` を検証する。期待件数は employees 100、departments 9、dept_emp 107、dept_manager 24、titles 168、salaries 1,154。主キー、外部キー、孤児参照、文字化けも必要に応じて確認する。
4. 削除や巻き戻しの検証前にバックアップを取得する。`task db:unseed` はseedの主キーに一致する行を削除し、`task db:rollback` はmigrationを1段階戻す。seed外の行が残ることを確認する。外部キー参照があるとseed削除は途中で止まり得るため、各表の件数と状態を確認して復旧する。
5. Submoduleとして使うときは任意の配置先を選べる。アプリ側のCompose `include` とTaskfile `includes` のパスを同じ配置先に合わせ、アプリ側Taskfileで `.env` を読み込む。親アプリから起動・migration・seed・状態確認を試し、接続先とComposeプロジェクトを照合する。
6. 検証結果は実行したDB、イメージタグまたはdigest、ホスト環境、成功した操作と未検証項目に分けて記録する。スキーマ・seedの改変内容は NOTICE.md に反映する。

## 制限

- SQL Server は x64 Linux の GitHub Actions で基本ライフサイクルを実行検証済み。この arm64 Mac と既定の `:latest` イメージは未検証。検証範囲は README を参照する。
- DB全体やボリュームの削除は共通Taskに含めない。隔離した開発用DBでのみ、対象と復旧手順を明示し、最終確認後に実行する。
- 元ダンプはGitへ追加しない。seedは手編集せず、`scripts/generate_seed.py` を変更して再生成する。

## エージェントからの入口

- Codex: `.agents/skills/employee-db/SKILL.md`（`$employee-db`）
- Claude Code: `.claude/skills/employee-db/SKILL.md`（`/employee-db`）

`SKILLS.md` 自体はスキルの自動検出名ではない。両入口の `SKILL.md` はこのファイルを参照する。
