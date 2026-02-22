from flask import Flask, render_template, request, redirect
import sqlite3
import datetime

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS water_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            liters REAL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add", methods=["POST"])
def add():
    liters = float(request.form["liters"])
    date = str(datetime.date.today())

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO water_usage (date, liters) VALUES (?, ?)", (date, liters))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT date, liters FROM water_usage")
    data = cursor.fetchall()
    conn.close()

    dates = [row[0] for row in data]
    liters = [row[1] for row in data]

    avg = sum(liters)/len(liters) if liters else 0
    leakage_alert = "⚠ Possible Leakage Detected!" if liters and liters[-1] > avg * 1.5 else "Normal Usage"

    return render_template("dashboard.html", dates=dates, liters=liters, alert=leakage_alert)

if __name__ == "__main__":
    app.run(debug=True)