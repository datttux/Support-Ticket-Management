
from flask import Flask, request, jsonify, render_template
import mysql.connector

app = Flask(
    __name__,
    template_folder="frontend",
    static_folder="frontend",
    static_url_path="/frontend"
)


# DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Navya@2005",
        database="support_api"
    )


# FRONTEND
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


# 1. GET ALL CUSTOMERS
@app.route("/api/customers", methods=["GET"])
def get_customers():
    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM customers ORDER BY id ASC")
        customers = cursor.fetchall()

        return jsonify(customers), 200

    except mysql.connector.Error as e:
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 2. POST CREATE TICKET
@app.route("/api/tickets", methods=["POST"])
def create_ticket():
    if not request.is_json:
        return jsonify({"error": "JSON content type required"}), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid JSON data"}), 400

    allowed_fields = {"customer_id", "subject", "priority", "status"}

    if set(data) - allowed_fields:
        return jsonify({"error": "Unknown fields"}), 400

    if "customer_id" not in data or "subject" not in data:
        return jsonify({"error": "Customer ID and subject are required"}), 400

    customer_id = data["customer_id"]

    if type(customer_id) != int or not 1 <= customer_id <= 2147483647:
        return jsonify({"error": "Invalid customer ID"}), 400

    if not isinstance(data["subject"], str):
        return jsonify({"error": "Invalid subject"}), 400

    subject = data["subject"].strip()

    if not subject or len(subject) > 120:
        return jsonify({"error": "Invalid subject"}), 400

    priority = data.get("priority", "medium")
    status = data.get("status", "open")

    if not isinstance(priority, str) or priority not in ["low", "medium", "high"]:
        return jsonify({"error": "Invalid priority"}), 400

    if not isinstance(status, str) or status != "open":
        return jsonify({"error": "New tickets must be open"}), 400

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT name FROM customers WHERE id = %s",
            (customer_id,)
        )
        customer = cursor.fetchone()

        if not customer:
            return jsonify({"error": "Customer not found"}), 400

        cursor.execute(
            """
            INSERT INTO tickets (customer_id, subject, priority, status)
            VALUES (%s, %s, %s, %s)
            """,
            (customer_id, subject, priority, status)
        )

        ticket_id = cursor.lastrowid
        db.commit()

        return jsonify({
            "id": ticket_id,
            "customer_id": customer_id,
            "customer_name": customer["name"],
            "subject": subject,
            "priority": priority,
            "status": status
        }), 201

    except mysql.connector.Error as e:
        if db and db.is_connected():
            db.rollback()
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 3. GET ALL TICKETS WITH FILTERS AND PAGINATION
@app.route("/api/tickets", methods=["GET"])
def get_tickets():
    allowed_params = {"status", "priority", "page", "page_size"}

    if set(request.args.keys()) - allowed_params:
        return jsonify({"error": "Unknown query parameter"}), 400

    for key in allowed_params:
        if len(request.args.getlist(key)) > 1:
            return jsonify({"error": "Repeated query parameter"}), 400

    status = request.args.get("status")
    priority = request.args.get("priority")
    page = request.args.get("page", "1")
    page_size = request.args.get("page_size", "10")

    if status is not None and status not in ["open", "in_progress", "resolved"]:
        return jsonify({"error": "Invalid status"}), 400

    if priority is not None and priority not in ["low", "medium", "high"]:
        return jsonify({"error": "Invalid priority"}), 400

    if not page.isdigit() or not page_size.isdigit():
        return jsonify({"error": "Invalid pagination values"}), 400

    page = int(page)
    page_size = int(page_size)

    if not 1 <= page <= 1000000:
        return jsonify({"error": "Invalid page"}), 400

    if not 1 <= page_size <= 100:
        return jsonify({"error": "Invalid page size"}), 400

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        query = """
            SELECT tickets.id, tickets.customer_id,
                   customers.name AS customer_name,
                   tickets.subject, tickets.priority, tickets.status
            FROM tickets
            JOIN customers ON tickets.customer_id = customers.id
        """

        conditions = []
        values = []

        if status is not None:
            conditions.append("tickets.status = %s")
            values.append(status)

        if priority is not None:
            conditions.append("tickets.priority = %s")
            values.append(priority)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY tickets.id ASC LIMIT %s OFFSET %s"
        values.extend([page_size, (page - 1) * page_size])

        cursor.execute(query, tuple(values))
        tickets = cursor.fetchall()

        return jsonify({
            "items": tickets,
            "page": page,
            "page_size": page_size
        }), 200

    except mysql.connector.Error as e:
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 4. GET SINGLE TICKET BY ID
@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT tickets.id, tickets.customer_id,
                   customers.name AS customer_name,
                   tickets.subject, tickets.priority, tickets.status
            FROM tickets
            JOIN customers ON tickets.customer_id = customers.id
            WHERE tickets.id = %s
            """,
            (ticket_id,)
        )

        ticket = cursor.fetchone()

        if not ticket:
            return jsonify({"error": "Ticket not found"}), 404

        return jsonify(ticket), 200

    except mysql.connector.Error as e:
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 5. PATCH UPDATE TICKET
@app.route("/api/tickets/<int:ticket_id>", methods=["PATCH"])
def update_ticket(ticket_id):
    if not request.is_json:
        return jsonify({"error": "JSON content type required"}), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid JSON data"}), 400

    allowed_fields = {"subject", "priority", "status"}

    if set(data) - allowed_fields:
        return jsonify({"error": "Unknown fields"}), 400

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM tickets WHERE id = %s",
            (ticket_id,)
        )
        ticket = cursor.fetchone()

        if not ticket:
            return jsonify({"error": "Ticket not found"}), 404

        updates = []
        values = []

        if "subject" in data:
            if not isinstance(data["subject"], str):
                return jsonify({"error": "Invalid subject"}), 400

            subject = data["subject"].strip()

            if not subject or len(subject) > 120:
                return jsonify({"error": "Invalid subject"}), 400

            updates.append("subject = %s")
            values.append(subject)

        if "priority" in data:
            if not isinstance(data["priority"], str) or data["priority"] not in ["low", "medium", "high"]:
                return jsonify({"error": "Invalid priority"}), 400

            updates.append("priority = %s")
            values.append(data["priority"])

        if "status" in data:
            if not isinstance(data["status"], str) or data["status"] not in ["open", "in_progress", "resolved"]:
                return jsonify({"error": "Invalid status"}), 400

            updates.append("status = %s")
            values.append(data["status"])

        if not updates:
            return jsonify({"error": "No valid fields to update"}), 400

        values.append(ticket_id)

        query = "UPDATE tickets SET " + ", ".join(updates) + " WHERE id = %s"
        cursor.execute(query, tuple(values))

        db.commit()

        cursor.execute(
            """
            SELECT tickets.id, tickets.customer_id,
                   customers.name AS customer_name,
                   tickets.subject, tickets.priority, tickets.status
            FROM tickets
            JOIN customers ON tickets.customer_id = customers.id
            WHERE tickets.id = %s
            """,
            (ticket_id,)
        )

        updated_ticket = cursor.fetchone()
        return jsonify(updated_ticket), 200

    except mysql.connector.Error as e:
        if db and db.is_connected():
            db.rollback()
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 6. DELETE TICKET (ONLY RESOLVED)
@app.route("/api/tickets/<int:ticket_id>", methods=["DELETE"])
def delete_ticket(ticket_id):
    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT status FROM tickets WHERE id = %s",
            (ticket_id,)
        )
        ticket = cursor.fetchone()

        if not ticket:
            return jsonify({"error": "Ticket not found"}), 404

        if ticket["status"] != "resolved":
            return jsonify({
                "error": "Only resolved tickets can be deleted"
            }), 409

        cursor.execute(
            "DELETE FROM tickets WHERE id = %s",
            (ticket_id,)
        )

        db.commit()
        return "", 204

    except mysql.connector.Error as e:
        if db and db.is_connected():
            db.rollback()
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# 7. GET TICKET REPORTS
@app.route("/api/reports/tickets", methods=["GET"])
def get_ticket_reports():
    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM tickets
            GROUP BY status
            """
        )

        results = cursor.fetchall()

        report = {
            "open": 0,
            "in_progress": 0,
            "resolved": 0
        }

        for row in results:
            report[row["status"]] = row["count"]

        return jsonify({
            "total_tickets": sum(report.values()),
            "status_counts": report
        }), 200

    except mysql.connector.Error as e:
        print("MySQL Error:", e)
        return jsonify({"error": "Database operation failed"}), 503

    finally:
        if cursor:
            cursor.close()
        if db and db.is_connected():
            db.close()


# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
