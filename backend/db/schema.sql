-- Drop tables if they exist to allow clean resets
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS customers;

-- 1. Customers Table
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT,
    credit_score INT,
    employment_status VARCHAR(50),
    annual_income NUMERIC
);

-- 2. Accounts Table
CREATE TABLE accounts (
    account_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    account_type VARCHAR(50), -- e.g., 'Savings', 'Checking'
    current_balance NUMERIC
);

-- 3. Transactions Table
CREATE TABLE transactions (
    transaction_id SERIAL PRIMARY KEY,
    account_id INT REFERENCES accounts(account_id) ON DELETE CASCADE,
    transaction_date DATE,
    amount NUMERIC,
    transaction_type VARCHAR(10), -- 'CREDIT' or 'DEBIT'
    category VARCHAR(50) -- e.g., 'Salary', 'Rent', 'Retail'
);