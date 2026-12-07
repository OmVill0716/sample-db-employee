-- SPDX-License-Identifier: MIT
-- Creates the application database, login and user for the SQL Server edition.
-- Run by the employee-db-init service with sqlcmd; $(DB_NAME), $(DB_USER) and
-- $(DB_PASSWORD) are sqlcmd scripting variables taken from the environment.
-- Idempotent. DB_NAME / DB_USER must be plain identifiers and DB_PASSWORD must
-- not contain a single quote. Validated on x64 Linux CI on 2026-12-07 (see README).
SET NOCOUNT ON;
IF DB_ID(N'$(DB_NAME)') IS NULL
    EXEC (N'CREATE DATABASE [$(DB_NAME)]');
GO
IF SUSER_ID(N'$(DB_USER)') IS NULL
    EXEC (N'CREATE LOGIN [$(DB_USER)] WITH PASSWORD = N''$(DB_PASSWORD)'', DEFAULT_DATABASE = [$(DB_NAME)]');
GO
USE [$(DB_NAME)];
GO
IF USER_ID(N'$(DB_USER)') IS NULL
    EXEC (N'CREATE USER [$(DB_USER)] FOR LOGIN [$(DB_USER)]');
IF IS_ROLEMEMBER(N'db_owner', N'$(DB_USER)') = 0
    EXEC (N'ALTER ROLE db_owner ADD MEMBER [$(DB_USER)]');
GO
