# Support Ticket Management API

A full-stack **Support Ticket Management** web application built with **Python (Flask)**, **MySQL**, and a vanilla **HTML/CSS/JavaScript** dashboard. It provides a RESTful API for managing customers and support tickets alongside an interactive frontend UI for tracking, filtering, updating, and reporting ticket statuses.

---

## Features

- **Live Summary Dashboard**: View total tickets and real-time counts broken down by status (`open`, `in_progress`, `resolved`).
- **Create Support Tickets**: Submit new tickets linked to existing customers with subject validation (1–120 characters) and priority levels (`low`, `medium`, `high`).
- **Filter & Paginate Tickets**: Filter tickets by `status` and `priority` with pagination support (`page`, `page_size`).
- **Update Ticket Details**: Edit ticket `subject`, `priority`, and `status` via `PATCH`.
- **Safe Deletion Rule**: Enforce business logic allowing deletion **only** when a ticket's status is `resolved` (returns `409 Conflict` otherwise).
- **Strict Input Validation & Error Handling**: Validates JSON content types, allowed fields, data types, and MySQL connection errors with clear HTTP status codes.
- **Postman Tested**: Includes Postman request/response screenshots for all 7 endpoints under [`postman pictures/`](postman%20pictures).

---

## Tech Stack

- **Backend**: Python, Flask
- **Database**: MySQL (`mysql-connector-python`)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (`Fetch API`)
- **API Testing**: Postman

---

## Project Structure

```text
Support Ticket Management/
├── app.py                              # Flask application, frontend route, and REST API endpoints
├── customers.sql                       # Database creation & customers table schema + seed data
├── tickets.sql                         # Tickets table schema + seed data & sample queries
├── requirements.txt                    # Python dependencies (Flask, mysql-connector-python)
├── Support_Ticket_Management_API.pptx  # Project presentation deck
├── README.md                           # Project documentation
├── frontend/
│   ├── index.html                      # Dashboard UI template served by Flask
│   ├── style.css                       # Responsive dashboard & table styling
│   └── script.js                       # Client-side Fetch API calls and DOM updates
└── postman pictures/                   # Postman test screenshots for each endpoint
    ├── 1.Get all customers.png
    ├── 2.Create a ticket.png
    ├── 3.Get all tickets.png
    ├── 4.Get ticket by ID.png
    ├── 5.Update ticket.png
    ├── 6.Delete resolved ticket.png
    └── 7.Get ticket reports.png
```

---

## Database Schema

Database name: **`support_api`**

### `customers` ([customers.sql](customers.sql))
| Column | Type | Constraints |
|---|---|---|
| `id` | `INT` | `AUTO_INCREMENT`, `PRIMARY KEY` |
| `name` | `VARCHAR(80)` | `NOT NULL` |
| `email` | `VARCHAR(120)` | `NOT NULL`, `UNIQUE` |

### `tickets` ([tickets.sql](tickets.sql))
| Column | Type | Constraints |
|---|---|---|
| `id` | `INT` | `AUTO_INCREMENT`, `PRIMARY KEY` |
| `customer_id` | `INT` | `NOT NULL`, `FOREIGN KEY` → `customers(id)` |
| `subject` | `VARCHAR(120)` | `NOT NULL` |
| `priority` | `ENUM('low', 'medium', 'high')` | `DEFAULT 'medium'` |
| `status` | `ENUM('open', 'in_progress', 'resolved')` | `DEFAULT 'open'` |

---

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/datttux/Support-Ticket-Management.git
cd Support-Ticket-Management
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up the MySQL database
Run the SQL scripts in order (using MySQL Workbench or the MySQL CLI) to create the `support_api` database, tables, and starter records:
1. Execute [`customers.sql`](customers.sql)
2. Execute [`tickets.sql`](tickets.sql)

### 4. Configure database credentials
Update `get_db_connection()` in [`app.py`](app.py) if your local MySQL host, username, or password differs:
```python
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_mysql_password",
        database="support_api"
    )
```

### 5. Run the Flask server
```bash
python app.py
```

### 6. Open the application
Navigate to:
```text
http://127.0.0.1:5000
```

---

## API Reference

Base URL: `http://127.0.0.1:5000`

| Method | Endpoint | Description | Success Code |
|---|---|---|---|
| `GET` | `/api/customers` | Retrieve all customers ordered by ID | `200 OK` |
| `POST` | `/api/tickets` | Create a new support ticket | `201 Created` |
| `GET` | `/api/tickets` | List tickets with optional filters & pagination | `200 OK` |
| `GET` | `/api/tickets/<id>` | Retrieve a single ticket by ID | `200 OK` |
| `PATCH` | `/api/tickets/<id>` | Update `subject`, `priority`, and/or `status` | `200 OK` |
| `DELETE` | `/api/tickets/<id>` | Delete a ticket (only if `status` is `resolved`) | `204 No Content` |
| `GET` | `/api/reports/tickets` | Get total tickets and count per status | `200 OK` |

### Endpoint Details

#### 1. Get All Customers
- **`GET /api/customers`**
- Returns a JSON array of customer objects (`id`, `name`, `email`).

#### 2. Create a Ticket
- **`POST /api/tickets`** (`Content-Type: application/json`)
- **Required fields**: `customer_id` (positive 32-bit integer), `subject` (non-empty string, max 120 chars)
- **Optional fields**: `priority` (`low` | `medium` | `high`, default `medium`), `status` (must be `open` if provided)
- **Example Request**:
  ```json
  {
    "customer_id": 1,
    "subject": "Wi-Fi not working",
    "priority": "high"
  }
  ```
- **Example Response (`201 Created`)**:
  ```json
  {
    "id": 4,
    "customer_id": 1,
    "customer_name": "Ananya Rao",
    "subject": "Wi-Fi not working",
    "priority": "high",
    "status": "open"
  }
  ```

#### 3. Get All Tickets (Filter & Pagination)
- **`GET /api/tickets`**
- **Optional Query Parameters**:
  - `status`: `open` | `in_progress` | `resolved`
  - `priority`: `low` | `medium` | `high`
  - `page`: integer `1`–`1000000` (default `1`)
  - `page_size`: integer `1`–`100` (default `10`)
- **Example**: `GET /api/tickets?status=open&priority=high&page=1&page_size=10`
- **Example Response (`200 OK`)**:
  ```json
  {
    "items": [
      {
        "id": 1,
        "customer_id": 1,
        "customer_name": "Ananya Rao",
        "subject": "Unable to log in",
        "priority": "high",
        "status": "open"
      }
    ],
    "page": 1,
    "page_size": 10
  }
  ```

#### 4. Get Ticket by ID
- **`GET /api/tickets/<id>`**
- Returns the matching ticket with `customer_name`, or `404 Not Found` if it does not exist.

#### 5. Update a Ticket
- **`PATCH /api/tickets/<id>`** (`Content-Type: application/json`)
- Accepts any subset of `subject`, `priority` (`low` | `medium` | `high`), and `status` (`open` | `in_progress` | `resolved`).
- **Example Request**:
  ```json
  {
    "status": "resolved",
    "priority": "low"
  }
  ```

#### 6. Delete a Resolved Ticket
- **`DELETE /api/tickets/<id>`**
- Deletes the ticket if `status == "resolved"` and returns `204 No Content`.
- Returns `409 Conflict` with `{"error": "Only resolved tickets can be deleted"}` if the ticket is still `open` or `in_progress`.

#### 7. Get Ticket Reports
- **`GET /api/reports/tickets`**
- **Example Response (`200 OK`)**:
  ```json
  {
    "total_tickets": 3,
    "status_counts": {
      "open": 1,
      "in_progress": 1,
      "resolved": 1
    }
  }
  ```

### Error Responses
| Status Code | Meaning |
|---|---|
| `400 Bad Request` | Invalid JSON, unknown/missing fields, or invalid parameter values |
| `404 Not Found` | Ticket ID does not exist |
| `409 Conflict` | Attempted to delete a ticket whose status is not `resolved` |
| `415 Unsupported Media Type` | Missing `application/json` content type on `POST`/`PATCH` |
| `503 Service Unavailable` | MySQL database connection or query failure |

---

## Postman Testing

Screenshots verifying each endpoint in Postman are available in [`postman pictures/`](postman%20pictures):

<details>
<summary>View Postman API Test Screenshots</summary>

1. **Get All Customers** — [`1.Get all customers.png`](postman%20pictures/1.Get%20all%20customers.png)
2. **Create a Ticket** — [`2.Create a ticket.png`](postman%20pictures/2.Create%20a%20ticket.png)
3. **Get All Tickets** — [`3.Get all tickets.png`](postman%20pictures/3.Get%20all%20tickets.png)
4. **Get Ticket by ID** — [`4.Get ticket by ID.png`](postman%20pictures/4.Get%20ticket%20by%20ID.png)
5. **Update Ticket** — [`5.Update ticket.png`](postman%20pictures/5.Update%20ticket.png)
6. **Delete Resolved Ticket** — [`6.Delete resolved ticket.png`](postman%20pictures/6.Delete%20resolved%20ticket.png)
7. **Get Ticket Reports** — [`7.Get ticket reports.png`](postman%20pictures/7.Get%20ticket%20reports.png)

</details>
