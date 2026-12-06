-- SPDX-License-Identifier: CC-BY-SA-3.0
-- Derived from the Employees Sample Database schema
-- (Copyright (C) 2007,2008, MySQL AB; schema: Giuseppe Maxia),
-- as obtained from CTU Employee (by Jan Motl), 2026-12-04.
-- License: CC BY-SA 3.0 Unported, https://creativecommons.org/licenses/by-sa/3.0/
-- See NOTICE.md for attribution and the modification history.
-- Dialect: SQL Server / T-SQL (ported from migrations/mariadb, 2026-12-06).
-- Mapping: int(11) -> int, varchar -> nvarchar (Unicode, same length),
-- enum('M','F') -> char(1) + CHECK, inline KEY -> CREATE INDEX (same names),
-- primary keys named <table>_pkey. MariaDB table options are dropped.
-- Table/column names, NULL/DEFAULT, primary key columns, index names and
-- foreign keys (including constraint names) follow the original DDL.
-- NOT EXECUTED on a supported SQL Server host yet (see README).

-- The original DDL has two identical foreign keys on dept_no
-- (dept_emp_ibfk_2 and dept_emp_ibfk_3). Both are kept as in the original.
-- +goose Up
CREATE TABLE dept_emp (
  emp_no int NOT NULL,
  dept_no char(4) NOT NULL,
  from_date date NOT NULL,
  to_date date NOT NULL,
  CONSTRAINT dept_emp_pkey PRIMARY KEY (emp_no, dept_no),
  CONSTRAINT dept_emp_ibfk_1 FOREIGN KEY (emp_no) REFERENCES employees (emp_no),
  CONSTRAINT dept_emp_ibfk_2 FOREIGN KEY (dept_no) REFERENCES departments (dept_no),
  CONSTRAINT dept_emp_ibfk_3 FOREIGN KEY (dept_no) REFERENCES departments (dept_no)
);
CREATE INDEX dept_emp_dept_no ON dept_emp (dept_no);
CREATE INDEX dept_emp_emp_no ON dept_emp (emp_no);

-- +goose Down
DROP TABLE dept_emp;
