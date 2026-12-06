-- SPDX-License-Identifier: CC-BY-SA-3.0
-- Derived from the Employees Sample Database schema
-- (Copyright (C) 2007,2008, MySQL AB; schema: Giuseppe Maxia),
-- as obtained from CTU Employee (by Jan Motl), 2026-12-04.
-- License: CC BY-SA 3.0 Unported, https://creativecommons.org/licenses/by-sa/3.0/
-- See NOTICE.md for attribution and the modification history.
-- Modification: table charset/collation changed from utf8mb3/utf8mb3_general_ci
-- to utf8mb4/utf8mb4_unicode_ci (2026-12-06). Other definitions follow the original DDL.
-- Dialect: MySQL (same DDL as migrations/mariadb).

-- The original DDL has two identical foreign keys on dept_no
-- (dept_emp_ibfk_2 and dept_emp_ibfk_3). Both are kept as in the original.
-- +goose Up
CREATE TABLE `dept_emp` (
  `emp_no` int(11) NOT NULL,
  `dept_no` char(4) NOT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  PRIMARY KEY (`emp_no`,`dept_no`),
  KEY `dept_emp_dept_no` (`dept_no`),
  KEY `dept_emp_emp_no` (`emp_no`),
  CONSTRAINT `dept_emp_ibfk_1` FOREIGN KEY (`emp_no`) REFERENCES `employees` (`emp_no`),
  CONSTRAINT `dept_emp_ibfk_2` FOREIGN KEY (`dept_no`) REFERENCES `departments` (`dept_no`),
  CONSTRAINT `dept_emp_ibfk_3` FOREIGN KEY (`dept_no`) REFERENCES `departments` (`dept_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- +goose Down
DROP TABLE `dept_emp`;
