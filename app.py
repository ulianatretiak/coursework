from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(
    __name__,
    template_folder="web/templates",
    static_folder="static"
)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "uliana01",
    "database": "notary_office",
    "charset": "utf8mb4"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/clients")
def clients():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT client_id, last_name, first_name, middle_name, passport_no, phone
        FROM clients
        ORDER BY client_id ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return render_template("clients.html", clients=rows)


@app.route("/notaries")
def notaries():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT *
        FROM notaries
        ORDER BY last_name
    """)
    rows = cursor.fetchall()
    conn.close()
    return render_template("notaries.html", notaries=rows)


@app.route("/services")
def services():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT service_id, service_name, description, base_fee
        FROM service_types
        ORDER BY service_id ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return render_template("services.html", services=rows)


@app.route("/appointments")
def appointments():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT a.appointment_id,
               a.appointment_dt,
               a.status,
               a.notes,
               c.last_name  AS client_last,
               c.first_name AS client_first,
               n.last_name  AS notary_last,
               n.first_name AS notary_first,
               s.service_name
        FROM appointments a
        JOIN clients c ON a.client_id = c.client_id
        JOIN notaries n ON a.notary_id = n.notary_id
        JOIN service_types s ON a.service_id = s.service_id
        ORDER BY a.appointment_dt DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return render_template("appointments.html", appointments=rows)


@app.route("/add_client", methods=["GET", "POST"])
def add_client():
    if request.method == "POST":
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO clients
            (last_name, first_name, middle_name, passport_no, phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            request.form["last_name"],
            request.form["first_name"],
            request.form["middle_name"],
            request.form["passport"],
            request.form["phone"]
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("clients"))
    return render_template("add_client.html")


@app.route("/delete_client/<int:client_id>")
def delete_client(client_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM appointments WHERE client_id = %s", (client_id,))
    cursor.execute("DELETE FROM documents WHERE client_id = %s", (client_id,))
    cursor.execute("DELETE FROM clients WHERE client_id = %s", (client_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("clients"))


@app.route("/delete_appointment/<int:appointment_id>")
def delete_appointment(appointment_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notarial_acts WHERE appointment_id = %s", (appointment_id,))
    cursor.execute("DELETE FROM appointments WHERE appointment_id = %s", (appointment_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("appointments"))


@app.route("/edit_appointment/<int:appointment_id>", methods=["GET", "POST"])
def edit_appointment(appointment_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        cursor.execute("""
            UPDATE appointments
            SET status = %s, notes = %s
            WHERE appointment_id = %s
        """, (
            request.form["status"],
            request.form["notes"],
            appointment_id
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("appointments"))

    cursor.execute("SELECT * FROM appointments WHERE appointment_id = %s", (appointment_id,))
    appointment = cursor.fetchone()
    conn.close()
    return render_template("edit_appointment.html", appointment=appointment)


@app.route("/admin")
def admin_panel():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT *
        FROM notaries
        ORDER BY last_name
    """)
    notaries = cursor.fetchall()
    conn.close()
    return render_template("admin_notaries.html", notaries=notaries)


@app.route("/admin/add_notary", methods=["GET", "POST"])
def admin_add_notary():
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        cursor.execute("""
            INSERT INTO notaries
            (last_name, first_name, middle_name, gender,
             license_number, phone, email, biography)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            request.form["last_name"],
            request.form["first_name"],
            request.form.get("middle_name"),
            request.form["gender"],
            request.form["license_number"],
            request.form["phone"],
            request.form.get("email"),
            request.form["biography"]
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("admin_panel"))

    return render_template("admin_add_notary.html")


@app.route("/admin/notary/<int:notary_id>")
def admin_notary_detail(notary_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM notaries
        WHERE notary_id = %s
    """, (notary_id,))
    notary = cursor.fetchone()

    conn.close()

    if notary is None:
        return "Нотаріус не знайдений", 404

    return render_template("admin_notary_detail.html", n=notary)

@app.route("/notary/<int:notary_id>")
def notary_detail(notary_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM notaries
        WHERE notary_id = %s
    """, (notary_id,))

    notary = cursor.fetchone()
    conn.close()

    if notary is None:
        return "Нотаріуса не знайдено", 404

    return render_template("notary_detail.html", n=notary)

@app.route("/delete_notary/<int:notary_id>")
def delete_notary(notary_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM notaries
        WHERE notary_id = %s
    """, (notary_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("notaries"))

@app.route("/clients/<int:client_id>")
def client_detail(client_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM clients
        WHERE client_id = %s
    """, (client_id,))
    client = cursor.fetchone()

    cursor.execute("""
        SELECT
            a.appointment_dt,
            a.status,
            a.notes,
            s.service_name,
            n.last_name AS notary_last,
            n.first_name AS notary_first
        FROM appointments a
        JOIN service_types s ON a.service_id = s.service_id
        JOIN notaries n ON a.notary_id = n.notary_id
        WHERE a.client_id = %s
        ORDER BY a.appointment_dt DESC
    """, (client_id,))

    history = cursor.fetchall()
    conn.close()

    return render_template(
        "client_detail.html",
        client=client,
        history=history
    )


@app.route("/add_appointment", methods=["GET", "POST"])
def add_appointment():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        client_id = request.form["client_id"]
        notary_id = request.form["notary_id"]
        service_id = request.form["service_id"]
        appointment_dt = request.form["appointment_dt"]
        notes = request.form["notes"]

        cursor.execute("""
            INSERT INTO appointments
            (client_id, notary_id, service_id, appointment_dt, status, notes)
            VALUES (%s, %s, %s, %s, 'new', %s)
        """, (client_id, notary_id, service_id, appointment_dt, notes))

        conn.commit()
        conn.close()
        return redirect("/appointments")

    cursor.execute("SELECT * FROM clients")
    clients = cursor.fetchall()

    cursor.execute("SELECT * FROM notaries")
    notaries = cursor.fetchall()

    cursor.execute("SELECT * FROM service_types")
    services = cursor.fetchall()

    conn.close()

    return render_template(
        "add_appointment.html",
        clients=clients,
        notaries=notaries,
        services=services
    )


if __name__ == "__main__":
    app.run(debug=True)

# python app.py