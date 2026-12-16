
-- Creating the tickets table
USE support_api;

CREATE TABLE tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    subject VARCHAR(120) NOT NULL,
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    status ENUM('open', 'in_progress', 'resolved') DEFAULT 'open',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- Adding sample tickets
INSERT INTO tickets (customer_id, subject, priority, status)
VALUES
(1, 'Unable to log in', 'high', 'open'),
(2, 'Invoice download fails', 'medium', 'in_progress'),
(3, 'Update contact details', 'low', 'resolved');


-- Viewing all tickets
SELECT * FROM tickets;


-- Displaying tickets along with customer names
SELECT
    tickets.id,
    customers.name,
    tickets.subject,
    tickets.priority,
    tickets.status
FROM tickets
JOIN customers
ON tickets.customer_id = customers.id;


-- Counting tickets based on their status
SELECT status, COUNT(*) AS total
FROM tickets
GROUP BY status;


-- Checking the tickets table structure
DESC tickets;


-- Displaying available tables
SHOW TABLES;
