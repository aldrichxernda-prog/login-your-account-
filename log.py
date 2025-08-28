from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import pymysql
from pymongo import MongoClient

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ========== SQLite ==========
def init_sqlite():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

# ========== MySQL ==========
mysql_conn = pymysql.connect(
    host='localhost', user='root', password='your_mysql_password', db='login_db'
)
mysql_cursor = mysql_conn.cursor()
mysql_cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(100) UNIQUE,
                        password VARCHAR(255))''')

# ========== MongoDB ==========
mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["login_db"]
mongo_users = mongo_db["users"]

# ========== Routes ==========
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
✅ Features of this website:

Register new users into SQLite, MySQL, MongoDB # pyright: ignore[reportUndefinedVariable]

login checks against all three databases

Redirects to a dashboard # type: ignore

Flash messages for invalid login or registration errors

If you want, I can also upgrade it with animations, gradients, and a modern glassmorphism style so it looks like a professional web app.

Do you want me to do that next?







You said:
ya


ChatGPT said:
Awesome 😎 Let’s upgrade your login website with a modern glassmorphism + gradient style so it looks slick and professional. # type: ignore

We’ll mostly update CSS, keeping HTML & Flask backend the same.

1️⃣ Updated CSS (static/style.css)
css
Copy code
/* Background Gradient */
body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background: linear-gradient(135deg, #4f46e5, #0ea5e9);
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  margin: 0;
}

/* Glassmorphism Login Box */
.login-box {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  border-radius: 20px;
  padding: 40px;
  width: 350px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  border: 1px solid rgba(255,255,255,0.2);
  color: #fff;
  transition: transform 0.3s ease;
}

.login-box:hover {
  transform: translateY(-5px);
}

.login-box h2 {
  margin-bottom: 25px;
  font-size: 28px;
  color: #fff;
  text-shadow: 1px 1px 5px rgba(0,0,0,0.5);
}

/* Input Fields */
.login-box input {
  width: 100%;
  padding: 12px 15px;
  margin: 12px 0;
  border-radius: 10px;
  border: none;
  outline: none;
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  font-size: 16px;
  transition: background 0.3s, transform 0.2s;
}

.login-box input:focus {
  background: rgba(255, 255, 255, 0.35);
  transform: scale(1.02);
}

/* Submit Button */
.login-box input[type="submit"] {
  background: linear-gradient(135deg, #3b82f6, #06b6d4);
  color: #fff;
  font-weight: bold;
  cursor: pointer;
  border-radius: 12px;
  transition: background 0.3s, transform 0.2s;
}

.login-box input[type="submit"]:hover {
  background: linear-gradient(135deg, #06b6d4, #3b82f6);
  transform: scale(1.05);
}

/* Links */
.login-box a {
  color: #fff;
  text-decoration: underline;
  transition: color 0.3s;
}

.login-box a:hover {
  color: #06b6d4;
}

/* Flash Messages */
p {
  font-size: 14px;
  margin: 5px 0;
  text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
}
 # pyright: ignore[reportInvalidTypeForm]