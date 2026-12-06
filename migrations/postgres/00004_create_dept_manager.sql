-- SPDX-License-Identifier: CC-BY-SA-3.0
-- Derived from the Employees Sample Database schema
-- (Copyright (C) 2007,2008, MySQL AB; schema: Giuseppe Maxia),
-- as obtained from CTU Employee (by Jan Motl), 2026-12-04.
-- License: CC BY-SA 3.0 Unported, https://creativecommons.org/licenses/by-sa/3.0/
-- See NOTICE.md for attribution and the modification history.
-- Dialect: PostgreSQL (ported from migrations/mariadb, 2026-12-06).
-- Mapping: int(11) -> integer, enum('M','F') -> char(1) + CHECK, inline KEY ->
-- CREATE INDEX (same names). MariaDB table options (ENGINE/CHARSET/COLLATE/
-- ROW_FORMAT) are dropped; text uses the database encoding (UTF8).
-- Table/column names, NULL/DEFAULT, primary keys, index names and foreign keys
-- (including constraint names) follow the original DDL.

-- +goose Up
CREATE TABLE dept_manager (
  dept_no char(4) NOT NULL,
  emp_no integer NOT NULL,
  from_date date NOT NULL,
  to_date date NOT NULL,
  PRIMARY KEY (emp_no, dept_no),
  CONSTRAINT dept_manager_ibfk_1 FOREIGN KEY (emp_no) REFERENCES employees (emp_no),
  CONSTRAINT dept_manager_ibfk_2 FOREIGN KEY (dept_no) REFERENCES departments (dept_no)
);
CREATE INDEX dept_manager_dept_no ON dept_manager (dept_no);
CREATE INDEX dept_manager_emp_no ON dept_manager (emp_no);

-- +goose Down
DROP TABLE dept_manager;
