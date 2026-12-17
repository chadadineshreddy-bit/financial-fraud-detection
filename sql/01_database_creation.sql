/*
 * 01_database_creation.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Target Engine: MySQL 8.0+
 *
 * Purpose:
 *   1. Provision the analytical database `financial_fraud_db`.
 *   2. Configure UTF-8 (utf8mb4) character set and collation.
 *   3. Select the database and run baseline verification queries.
 */

CREATE DATABASE IF NOT EXISTS financial_fraud_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE financial_fraud_db;

-- Verification queries
SELECT DATABASE() AS active_database;
SELECT VERSION() AS mysql_version;
SHOW CREATE DATABASE financial_fraud_db;
SHOW VARIABLES LIKE 'character_set_database';
SHOW VARIABLES LIKE 'collation_database';
