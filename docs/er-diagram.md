# ER図

[データベース資料の目次](README.md) · [DB別の物理実装](db-differences.md)

```mermaid
erDiagram
    employees ||--o{ dept_emp : "所属履歴"
    departments ||--o{ dept_emp : "所属履歴"
    employees ||--o{ dept_manager : "管理履歴"
    departments ||--o{ dept_manager : "管理履歴"
    employees ||--o{ titles : "役職履歴"
    employees ||--o{ salaries : "給与履歴"

    employees {
        integer emp_no PK
        date birth_date
        varchar_14 first_name
        varchar_16 last_name
        gender_M_F gender
        date hire_date
    }
    departments {
        char_4 dept_no PK
        varchar_40 dept_name
    }
    dept_emp {
        integer emp_no PK, FK
        char_4 dept_no PK, FK
        date from_date
        date to_date
    }
    dept_manager {
        char_4 dept_no PK, FK
        integer emp_no PK, FK
        date from_date
        date to_date
    }
    titles {
        integer emp_no PK, FK
        varchar_50 title PK
        date from_date PK
        date to_date
    }
    salaries {
        integer emp_no PK, FK
        integer salary
        date from_date PK
        date to_date
    }
```

図中の `varchar_14` などは長さを表す説明用の記号です。`gender_M_F` は `M` または `F` の値を表します。関係線は論理的な参照を1本ずつ描いています。実DDLには `dept_emp.dept_no` から `departments.dept_no` への同内容の外部キーが2本あります。各列のNULL可否や意味は[テーブルごとの資料](README.md)を参照してください。

この図は [Employees Sample Database](https://github.com/datacharmer/test_db) のスキーマに由来します。Copyright (C) 2007,2008, MySQL AB。改変内容・CC BY-SA 3.0 の表示は [NOTICE.md](../NOTICE.md) を参照してください。
