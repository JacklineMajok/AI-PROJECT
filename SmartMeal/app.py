from flask import Flask, render_template, request, jsonify
from recommender import (
    load_meals,
    recommend_meals,
    validate_preferences
)

app = Flask(__name__)


# Display the homepage
@app.route("/")
def home():
    return render_template("index.html")

# Find Meals page
@app.route("/find-meals")
def find_meals():
    return render_template("find_meals.html")


# Recommendations page
@app.route("/results")
def results():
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


if __name__ == "__main__":
    app.run(debug=True)