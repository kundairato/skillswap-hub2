from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "skillswap_secret"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():

    db = get_db()

    skills = db.execute("SELECT * FROM skills").fetchall()

    return render_template("index.html", skills=skills)


@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()

        db.execute(
        "INSERT INTO users(username,email,password) VALUES (?,?,?)",
        (username,email,password)
        )

        db.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        db = get_db()

        user = db.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username,password)
        ).fetchone()

        if user:
            session["user"] = username
            return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


@app.route("/offer", methods=["POST"])
def offer():

    if "user" not in session:
        return redirect("/login")

    name = session["user"]

    offer = request.form["offer"]

    need = request.form["need"]

    db = get_db()

    db.execute(
    "INSERT INTO skills(name,offer,need) VALUES (?,?,?)",
    (name,offer,need)
    )

    db.commit()

    return redirect("/")


@app.route("/profile/<username>")
def profile(username):

    db = get_db()

    user = db.execute(
    "SELECT * FROM users WHERE username=?",
    (username,)
    ).fetchone()

    ratings = db.execute(
    "SELECT AVG(rating) as avg_rating FROM ratings WHERE user=?",
    (username,)
    ).fetchone()

    return render_template("profile.html", user=user, ratings=ratings)


@app.route("/message/<receiver>", methods=["GET","POST"])
def message(receiver):

    if "user" not in session:
        return redirect("/login")

    sender = session["user"]

    db = get_db()

    if request.method == "POST":

        message = request.form["message"]

        db.execute(
        "INSERT INTO messages(sender,receiver,message) VALUES (?,?,?)",
        (sender,receiver,message)
        )

        db.commit()

    messages = db.execute(
    "SELECT * FROM messages WHERE sender=? AND receiver=?",
    (sender,receiver)
    ).fetchall()

    return render_template("messages.html", messages=messages, receiver=receiver)


@app.route("/rate/<username>", methods=["POST"])
def rate(username):

    rating = request.form["rating"]

    db = get_db()

    db.execute(
    "INSERT INTO ratings(user,rating) VALUES (?,?)",
    (username,rating)
    )

    db.commit()

    return redirect("/")
    

if __name__ == "__main__":
    app.run(debug=True)