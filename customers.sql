
-- =========================================
-- Project: Support Ticket Management API
-- Member 1: Database and Customer Table
-- =========================================

-- Step 1: Create the database
CREATE DATABASE support_api;

-- Step 2: Select the database
USE support_api;

-- Step 3: Create the customers table
CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY, -- Unique customer ID
    name VARCHAR(80) NOT NULL,         -- Customer name
    email VARCHAR(120) NOT NULL UNIQUE -- Unique customer email
)
ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4;

-- Step 4: Insert the three starter customer records
INSERT INTO customers (name, email)
VALUES
('Ananya Rao', 'ananya@example.com'),
('Ravi Kumar', 'ravi@example.com'),
('Meera Shah', 'meera@example.com');

-- Step 5: Display all customer records
SELECT * FROM customers;

-- Step 6: Check the customers table structure
DESC customers;

-- Step 7: Check the total number of customers
SELECT COUNT(*) AS total_customers
FROM customers;
