-- Insert Mock Customers
INSERT INTO customers (name, age, credit_score, employment_status, annual_income) VALUES
('Alice Chen', 34, 780, 'Employed', 120000.00), -- High value, good candidate
('Bob Smith', 28, 590, 'Freelance', 45000.00),  -- Lower value, risky candidate
('Priya Raman', 41, 810, 'Employed', 155000.00),
('Daniel Brooks', 52, 735, 'Business Owner', 95000.00),
('Sofia Martinez', 31, 720, 'Employed', 78000.00),
('Noah Williams', 46, 690, 'Self-Employed', 88000.00),
('Maya Patel', 29, 765, 'Employed', 102000.00);

-- Insert Mock Accounts
INSERT INTO accounts (customer_id, account_type, current_balance) VALUES
(1, 'Checking', 15000.00),
(1, 'Savings', 50000.00),
(2, 'Checking', 1200.00),
(3, 'Savings', 82000.00),
(3, 'Checking', 24000.00),
(4, 'Current', 46000.00),
(5, 'Checking', 18500.00),
(6, 'Savings', 31000.00),
(7, 'Checking', 29000.00);

-- Insert Mock Transactions
INSERT INTO transactions (account_id, transaction_date, amount, transaction_type, category) VALUES
-- Alice's Transactions (High income, large recent medical/home expense might trigger loan need)
(1, CURRENT_DATE - INTERVAL '5 days', 8000.00, 'CREDIT', 'Salary'),
(1, CURRENT_DATE - INTERVAL '2 days', 5000.00, 'DEBIT', 'Home Renovation'),
-- Bob's Transactions
(3, CURRENT_DATE - INTERVAL '10 days', 1500.00, 'CREDIT', 'Freelance Payment'),
(3, CURRENT_DATE - INTERVAL '1 day', 1400.00, 'DEBIT', 'Rent'),
-- Additional high-potential customers for varied CRM prompts
(4, CURRENT_DATE - INTERVAL '7 days', 12000.00, 'CREDIT', 'Salary'),
(4, CURRENT_DATE - INTERVAL '3 days', 9000.00, 'DEBIT', 'Investment'),
(5, CURRENT_DATE - INTERVAL '8 days', 18000.00, 'CREDIT', 'Business Revenue'),
(5, CURRENT_DATE - INTERVAL '4 days', 7000.00, 'DEBIT', 'Supplier Payment'),
(6, CURRENT_DATE - INTERVAL '12 days', 6500.00, 'CREDIT', 'Salary'),
(6, CURRENT_DATE - INTERVAL '6 days', 2800.00, 'DEBIT', 'Travel'),
(7, CURRENT_DATE - INTERVAL '9 days', 9000.00, 'CREDIT', 'Consulting Income'),
(7, CURRENT_DATE - INTERVAL '2 days', 4200.00, 'DEBIT', 'Retail');
