
const API = "/api";


// DISPLAY MESSAGE
function showMessage(message) {
    document.getElementById("message").textContent = message;
}


// LOAD CUSTOMERS
async function loadCustomers() {
    try {
        const response = await fetch(`${API}/customers`);
        const customers = await response.json();

        if (!response.ok) {
            showMessage("Unable to load customers");
            return;
        }

        const dropdown = document.getElementById("customer");

        dropdown.innerHTML =
            '<option value="">Select Customer</option>';

        customers.forEach(customer => {
            const option = document.createElement("option");

            option.value = customer.id;
            option.textContent = customer.name;

            dropdown.appendChild(option);
        });

    } catch (error) {
        showMessage("Unable to connect to server");
    }
}


// CREATE TICKET
document.getElementById("ticketForm").addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        const customer_id = Number(
            document.getElementById("customer").value
        );

        const subject = document.getElementById("subject").value.trim();

        const priority = document.getElementById("priority").value;

        try {
            const response = await fetch(`${API}/tickets`, {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    customer_id: customer_id,
                    subject: subject,
                    priority: priority
                })
            });

            const data = await response.json();

            if (response.ok) {
                showMessage("Ticket created successfully!");

                document.getElementById("ticketForm").reset();

                loadTickets();
                loadReports();

            } else {
                showMessage(data.error || "Unable to create ticket");
            }

        } catch (error) {
            showMessage("Server connection failed");
        }
    }
);


// LOAD ALL TICKETS
async function loadTickets() {

    const status = document.getElementById("statusFilter").value;

    const priority = document.getElementById("priorityFilter").value;

    let url = `${API}/tickets?page=1&page_size=100`;

    if (status) {
        url += `&status=${encodeURIComponent(status)}`;
    }

    if (priority) {
        url += `&priority=${encodeURIComponent(priority)}`;
    }

    try {
        const response = await fetch(url);

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error || "Unable to load tickets");
            return;
        }

        const tickets = data.items;

        const table = document.getElementById("ticketTable");

        table.innerHTML = "";

        if (tickets.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="6">No tickets found</td>
                </tr>
            `;
            return;
        }

        tickets.forEach(ticket => {

            const row = document.createElement("tr");

            const values = [
                ticket.id,
                ticket.customer_name,
                ticket.subject,
                ticket.priority,
                ticket.status.replace("_", " ")
            ];

            values.forEach(value => {
                const cell = document.createElement("td");

                cell.textContent = value;

                row.appendChild(cell);
            });

            const actionCell = document.createElement("td");

            // UPDATE BUTTON
            const updateButton = document.createElement("button");

            updateButton.textContent = "Update";

            updateButton.onclick = function() {
                updateTicket(ticket.id);
            };

            // DELETE BUTTON
            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";

            deleteButton.className = "secondary";

            deleteButton.disabled = ticket.status !== "resolved";

            deleteButton.onclick = function() {
                deleteTicket(ticket.id);
            };

            actionCell.appendChild(updateButton);
            actionCell.appendChild(deleteButton);

            row.appendChild(actionCell);

            table.appendChild(row);
        });

    } catch (error) {
        showMessage("Unable to connect to server");
    }
}


// UPDATE TICKET
async function updateTicket(id) {

    const status = prompt(
        "Enter status: open, in_progress, resolved"
    );

    if (status === null) {
        return;
    }

    const priority = prompt(
        "Enter priority: low, medium, high"
    );

    if (priority === null) {
        return;
    }

    try {
        const response = await fetch(`${API}/tickets/${id}`, {

            method: "PATCH",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                status: status.trim(),
                priority: priority.trim()
            })
        });

        const data = await response.json();

        if (response.ok) {
            showMessage("Ticket updated successfully!");

            loadTickets();
            loadReports();

        } else {
            showMessage(data.error || "Unable to update ticket");
        }

    } catch (error) {
        showMessage("Server connection failed");
    }
}


// DELETE TICKET
async function deleteTicket(id) {

    const confirmDelete = confirm(
        "Are you sure you want to delete this resolved ticket?"
    );

    if (!confirmDelete) {
        return;
    }

    try {
        const response = await fetch(`${API}/tickets/${id}`, {
            method: "DELETE"
        });

        if (response.status === 204) {
            showMessage("Ticket deleted successfully!");

            loadTickets();
            loadReports();

        } else {
            const data = await response.json();

            showMessage(data.error || "Unable to delete ticket");
        }

    } catch (error) {
        showMessage("Server connection failed");
    }
}


// LOAD TICKET REPORTS
async function loadReports() {

    try {
        const response = await fetch(`${API}/reports/tickets`);

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error || "Unable to load reports");
            return;
        }

        document.getElementById("totalTickets").textContent =
            data.total_tickets;

        document.getElementById("openTickets").textContent =
            data.status_counts.open;

        document.getElementById("progressTickets").textContent =
            data.status_counts.in_progress;

        document.getElementById("resolvedTickets").textContent =
            data.status_counts.resolved;

    } catch (error) {
        showMessage("Unable to load reports");
    }
}


// CLEAR FILTERS
function clearFilters() {

    document.getElementById("statusFilter").value = "";

    document.getElementById("priorityFilter").value = "";

    loadTickets();
}


// LOAD DATA WHEN PAGE OPENS
loadCustomers();
loadTickets();
loadReports();
