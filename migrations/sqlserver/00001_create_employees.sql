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

-- +goose Up
CREATE TABLE employees (
  emp_no int NOT NULL,
  birth_date date NOT NULL,
  first_name nvarchar(14) NOT NULL,
  last_name nvarchar(16) NOT NULL,
  gender char(1) NOT NULL,
  hire_date date NOT NULL,
  CONSTRAINT employees_pkey PRIMARY KEY (emp_no),
  CONSTRAINT employees_gender_check CHECK (gender IN ('M', 'F'))
);

-- +goose Down
DROP TABLE employees;
