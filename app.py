from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from datetime import date

app = Flask(green_campus)
app.secret_key = "change-this-secret-key"

# Update these settings to match your MySQL installation.

import os
import mysql.connector

DB_CONFIG = {
    "host": os.getenv("MYSQLHOST", "localhost"),
    "port": int(os.getenv("MYSQLPORT", "3306")),
    "user": os.getenv("MYSQLUSER", "root"),
    "password": os.getenv("MYSQLPASSWORD", "BQKNgHltZGCAUqrzoiNxpjKDYviZUrbs"),
    "database": os.getenv("MYSQLDATABASE", "green_campus")
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

@app.route("/")
def index():
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) AS total FROM resource_records")
        total_records = cur.fetchone()["total"]
        cur.execute("""SELECT resource_type, SUM(quantity) AS total
                       FROM resource_records GROUP BY resource_type""")
        totals = cur.fetchall()
        cur.execute("""SELECT * FROM resource_records
                       ORDER BY record_date DESC, id DESC LIMIT 8""")
        recent = cur.fetchall()
        cur.close()
        conn.close()
        return render_template("index.html", total_records=total_records,
                               totals=totals, recent=recent)
    except Error as e:
        return render_template("index.html", total_records=0, totals=[],
                               recent=[], db_error=str(e))

@app.route("/add", methods=["GET", "POST"])
def add_record():
    if request.method == "POST":
        resource_type = request.form.get("resource_type", "").strip()
        quantity = request.form.get("quantity", "").strip()
        unit = request.form.get("unit", "").strip()
        record_date = request.form.get("record_date", "").strip()
        location = request.form.get("location", "").strip()
        notes = request.form.get("notes", "").strip()

        if resource_type not in ("Electricity", "Water", "Waste") or not quantity or not unit or not record_date:
            flash("Please complete all required fields.")
            return redirect(url_for("add_record"))
        try:
            quantity = float(quantity)
            if quantity < 0:
                raise ValueError
        except ValueError:
            flash("Quantity must be a valid non-negative number.")
            return redirect(url_for("add_record"))

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""INSERT INTO resource_records
                (resource_type, quantity, unit, record_date, location, notes)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (resource_type, quantity, unit, record_date, location, notes))
            conn.commit()
            cur.close()
            conn.close()
            flash("Record added successfully.")
            return redirect(url_for("records"))
        except Error as e:
            flash("Database error: " + str(e))
            return redirect(url_for("add_record"))
    return render_template("add_record.html", today=date.today().isoformat())

@app.route("/records")
def records():
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM resource_records ORDER BY record_date DESC, id DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return render_template("records.html", rows=rows)
    except Error as e:
        return render_template("records.html", rows=[], db_error=str(e))

@app.route("/delete/<int:record_id>", methods=["POST"])
def delete_record(record_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM resource_records WHERE id=%s", (record_id,))
        conn.commit()
        cur.close()
        conn.close()
        flash("Record deleted.")
    except Error as e:
        flash("Database error: " + str(e))
    return redirect(url_for("records"))

if __name__ == "__main__":
    app.run(debug=True)
