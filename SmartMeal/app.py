import os
import secrets
import sqlite3
import hmac
import re

from pathlib import Path

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, flash, abort
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_db_connection, init_db

from flask import Flask, render_template, request, jsonify
from recommender import (
    load_meals,
    recommend_meals,
    validate_preferences
)

app = Flask(__name__)

# Initialize the database
init_db()

# Configure a persistent secret key
secret_file = Path(app.instance_path) / "secret_key"
secret_file.parent.mkdir(parents=True, exist_ok=True)

if not secret_file.exists():
    secret_file.write_text(secrets.token_hex(32))

app.config["SECRET_KEY"] = (
    os.environ.get("SECRET_KEY")
    or secret_file.read_text().strip()
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

# Display the homepage
@app.route("/")
def home():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    return render_template("index.html")

# Find Meals page
@app.route("/find-meals")
def find_meals():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    return render_template("find_meals.html")


# Recommendations page
@app.route("/results")
def results():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    return render_template("results.html")


# About page
@app.route("/about")
def about():
    return render_template("about.html")



# Provide meal data to the frontend
@app.route("/api/meals")
def get_meals():
    return jsonify(load_meals())


# Generate meal recommendations
@app.route("/api/recommend", methods=["POST"])
def recommend():
    if not session.get("user_id"):
        return jsonify({
            "error": "Please log in first."
        }), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request."}), 400

        budget = float(data.get("budget", 0))

        if not 0 < budget < float("inf"):
            return jsonify({
                "error": "Please enter a valid positive budget."
            }), 400

        ingredients = data.get("ingredients", [])

        if isinstance(ingredients, str):
            ingredients = ingredients.split(",")

        if not isinstance(ingredients, list) or not all(
            isinstance(item, str) for item in ingredients
        ):
            return jsonify({
                "error": "Invalid ingredients."
            }), 400

        meal_type = data.get("meal_type", "any")
        category = data.get("food_category", "any")

        if not isinstance(meal_type, str) or not isinstance(category, str):
            return jsonify({
                "error": "Invalid preferences."
            }), 400

        meal_type, category = validate_preferences(
            meal_type, category
        )

        mode = data.get("mode", "flexible")

        if mode not in ("flexible", "strict"):
            return jsonify({
                "error": "Invalid recommendation mode."
            }), 400

        meals = load_meals()

        recommendations = recommend_meals(
            meals,
            budget,
            ingredients,
            meal_type,
            category
        )

        # Cook now mode
        if mode == "strict":
            recommendations = [
                meal for meal in recommendations
                if not meal["missing_ingredients"]
            ]

        return jsonify({
            "recommendations": recommendations[:5],
            "total_matches": len(recommendations)
        })

    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


# ==========================================
# AUTHENTICATION AND USER ACCOUNTS
# ==========================================

def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


def validate_csrf():
    expected = session.get("csrf_token", "")
    submitted = request.form.get("csrf_token", "")

    if not expected or not hmac.compare_digest(
        expected, submitted
    ):
        abort(400)


# User registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if session.get("user_id"):
        return redirect(url_for("home"))

    if request.method == "POST":

        validate_csrf()

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        # Validate user input
        if not full_name or not email or not password:
            flash("Please complete all fields.", "error")
            return render_template("register.html")

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            flash("Enter a valid email address.", "error")
            return render_template("register.html")

        if len(password) < 8 or len(password) > 128:
            flash(
                "Password must contain 8 to 128 characters.",
                "error"
            )
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        # Securely hash the password
        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (full_name, email, password_hash)
            )

            conn.commit()

        except sqlite3.IntegrityError:
            flash(
                "An account with this email already exists.",
                "error"
            )
            return render_template("register.html")

        finally:
            conn.close()

        flash(
            "Account created successfully! Please log in.",
            "success"
        )

        return redirect(url_for("login"))

    return render_template("register.html")


# User login
@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("user_id"):
        return redirect(url_for("home"))

    if request.method == "POST":

        validate_csrf()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        conn = get_db_connection()

        try:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        finally:
            conn.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]

            flash("Welcome back to SmartMeal!", "success")

            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# User logout
@app.route("/logout", methods=["POST"])
def logout():

    validate_csrf()

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# User profile
@app.route("/profile")
def profile():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        user = conn.execute(
            """
            SELECT id, full_name, email, created_at
            FROM users
            WHERE id = ?
            """,
            (session["user_id"],)
        ).fetchone()

    finally:
        conn.close()

    if user is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template("profile.html", user=user)


if __name__ == "__main__":
    app.run(debug=True)

@app.route("/saved-meals")
def saved_meals():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    connection = get_db_connection()

    saved = connection.execute(
        """
        SELECT meal_id, saved_at
        FROM saved_meals
        WHERE user_id = ?
        ORDER BY saved_at DESC
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    all_meals = {
        str(meal["meal_id"]): meal
        for meal in load_meals()
    }

    favourites = []

    for item in saved:

        meal = all_meals.get(str(item["meal_id"]))

        if meal:
            favourites.append(meal)

    return render_template(
        "saved_meals.html",
        meals=favourites
    )
