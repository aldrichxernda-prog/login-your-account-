from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import pymysql
from pymongo import MongoClient

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ===== SQLite =====
def init_sqlite():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

# ===== MySQL =====
mysql_conn = pymysql.connect(
    host='localhost', user='root', password='your_mysql_password', db='login_db'
)
mysql_cursor = mysql_conn.cursor()
mysql_cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(100) UNIQUE,
                        password VARCHAR(255))''')

# ===== MongoDB =====
mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["login_db"]
mongo_users = mongo_db["users"]

# ===== Routes =====
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        # SQLite
        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
        except:
            flash("Username already exists in SQLite")
            return redirect(url_for("register"))

        # MySQL
        try:
            mysql_cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            mysql_conn.commit()
        except:
            flash("Username already exists in MySQL")
            return redirect(url_for("register"))

        # MongoDB
        if mongo_users.find_one({"username": username}):
            flash("Username already exists in MongoDB")
            return redirect(url_for("register"))
        mongo_users.insert_one({"username": username, "password": password})

        flash("Registration successful! Please login.")
        return redirect(url_for("home"))

    return render_template("register.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    # SQLite check
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    if result and check_password_hash(result[0], password):
        session["username"] = username
        return redirect(url_for("dashboard"))

    # MySQL check
    mysql_cursor.execute("SELECT password FROM users WHERE username=%s", (username,))
    result = mysql_cursor.fetchone()
    if result and check_password_hash(result[0], password):
        session["username"] = username
        return redirect(url_for("dashboard"))

    # MongoDB check
    user = mongo_users.find_one({"username": username})
    if user and check_password_hash(user["password"], password):
        session["username"] = username
        return redirect(url_for("dashboard"))

    flash("Invalid username or password")
    return redirect(url_for("home"))

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("home"))
    return render_template("dashboard.html", username=session["username"])

if __name__ == "__main__":
    init_sqlite()
    app.run(debug=True)

