import csv
from pathlib import Path

PRIORITIES = {"balanced": (0.5, 0.3, 0.2), "budget": (0.25, 0.15, 0.6), "ingredients": (0.7, 0.2, 0.1)}

DATA_PATH = Path(__file__).parent / "data" / "meals.csv"


# Load and preprocess the meal dataset
def load_meals():
    meals = []

    with open(DATA_PATH, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:

            # Skip empty records
            if not row.get("meal_id", "").strip():
                continue

            # Remove unnecessary empty columns
            clean_row = {
                key: value
                for key, value in row.items()
                if key
            }

            # Convert estimated cost to a number
            clean_row["estimated_cost"] = float(
                clean_row["estimated_cost"]
            )

            meals.append(clean_row)

    return meals


# Filter meals based on the user's budget
def filter_by_budget(meals, budget):
    affordable_meals = []

    for meal in meals:
        if meal["estimated_cost"] <= budget:
            affordable_meals.append(meal)

    return affordable_meals

# Calculate ingredient similarity
def ingredient_similarity(meal, user_ingredients):

    meal_ingredients = {
        ingredient.strip().lower()
        for ingredient in meal["ingredients"].split(";")
        if ingredient.strip()
    }

    available_ingredients = {
        ingredient.strip().lower()
        for ingredient in user_ingredients
        if ingredient.strip()
    }

    # Find matching and missing ingredients
    matched = meal_ingredients & available_ingredients
    missing = meal_ingredients - available_ingredients

    # Calculate similarity score
    if meal_ingredients:
        score = len(matched) / len(meal_ingredients)
    else:
        score = 0

    return score, matched, missing

# Calculate food preference similarity
def preference_similarity(meal, preferred_type, preferred_category):

    meal_types = {
        item.strip().lower()
        for item in meal["meal_type"].split(";")
    }

    meal_category = meal["food_category"].strip().lower()

    preferred_type = preferred_type.strip().lower()
    preferred_category = preferred_category.strip().lower()

    # Check meal type preference
    if preferred_type == "any" or preferred_type in meal_types:
        type_score = 1
    else:
        type_score = 0

    # Check food category preference
    if preferred_category == "any" or preferred_category == meal_category:
        category_score = 1
    else:
        category_score = 0

    # Calculate overall preference score
    preference_score = (type_score + category_score) / 2

    return preference_score

# Calculate budget score
def budget_score(meal, budget):

    if budget <= 0:
        return 0

    cost = meal["estimated_cost"]

    score = (budget - cost) / budget

    return max(0, min(1, score))

# Generate and rank meal recommendations
def recommend_meals(meals, budget, user_ingredients,
                    preferred_type, preferred_category, priority="balanced"):

    if priority not in PRIORITIES:
        raise ValueError("Invalid priority.")
    if not 0 < budget < float("inf"):
        raise ValueError("Invalid budget.")
    wi, wp, wb = PRIORITIES[priority]
    recommendations = []

    affordable_meals = filter_by_budget(meals, budget)

    for meal in affordable_meals:

        # Calculate individual scores
        i_score, matched, missing = ingredient_similarity(
            meal, user_ingredients
        )

        p_score = preference_similarity(
            meal, preferred_type, preferred_category
        )

        b_score = budget_score(meal, budget)

        # Calculate weighted recommendation score
        final_score = (
            wi * i_score +
            wp * p_score +
            wb * b_score
        )

        # Store meal and recommendation details
        result = meal.copy()

        result["ingredient_score"] = i_score
        result["preference_score"] = p_score
        result["budget_score"] = b_score
        result["final_score"] = final_score
        result["priority"] = priority
        result["weights"] = {"ingredients": wi, "preferences": wp, "budget": wb}
        result["matched_ingredients"] = sorted(matched)
        result["missing_ingredients"] = sorted(missing)
        result["remaining_budget"] = (
            budget - meal["estimated_cost"]
        )

        recommendations.append(result)

    # Rank meals from highest to lowest score
    recommendations.sort(
        key=lambda meal: meal["final_score"],
        reverse=True
    )

    return recommendations

# Validate user preferences
def validate_preferences(preferred_type, preferred_category):

    valid_types = {
        "breakfast", "lunch", "dinner", "snack", "any"
    }

    valid_categories = {
        "vegetarian", "vegan", "chicken", "fish",
        "meat", "mixed protein", "any"
    }

    preferred_type = preferred_type.strip().lower()
    preferred_category = preferred_category.strip().lower()

    if preferred_type not in valid_types:
        raise ValueError("Invalid meal type selected.")

    if preferred_category not in valid_categories:
        raise ValueError("Invalid food category selected.")

    return preferred_type, preferred_category

# Test the recommendation engine
if __name__ == "__main__":
    meals = load_meals()

    print("Welcome to SmartMeal!")
    print("Total meals available:", len(meals))

    try:
        budget = float(input("Enter your budget (GHS): "))

        if not 0 < budget < float("inf"):
            print("Please enter a valid positive budget.")

        else:
            ingredients_input = input(
                "Enter your available ingredients (separated by commas): "
            )

            user_ingredients = ingredients_input.split(",")

            print("\nMeal types: breakfast, lunch, dinner, snack, any")
            preferred_type = input("Enter preferred meal type: ")

            print("\nFood categories: vegetarian, vegan, chicken, fish, meat, mixed protein, any")
            preferred_category = input("Enter preferred food category: ")
            preferred_type, preferred_category = validate_preferences(
                preferred_type, preferred_category
            )

            # Generate ranked recommendations
            recommendations = recommend_meals(
                meals,
                budget,
                user_ingredients,
                preferred_type,
                preferred_category
            )

            print("\nSMARTMEAL - TOP 5 RECOMMENDATIONS")
            print("=" * 50)

            if not recommendations:
                print("No meals found within your budget.")

            for rank, meal in enumerate(recommendations[:5], start=1):

                print(f"\nRank {rank}: {meal['meal_name']}")
                print(f"Country: {meal['country']}")
                print(f"Meal type: {meal['meal_type']}")
                print(f"Food category: {meal['food_category']}")
                print(f"Estimated cost: GHS {meal['estimated_cost']:.2f}")
                print(f"Remaining budget: GHS {meal['remaining_budget']:.2f}")

                print(f"Ingredient match: {meal['ingredient_score'] * 100:.2f}%")
                print(f"Preference match: {meal['preference_score'] * 100:.2f}%")
                print(f"Budget score: {meal['budget_score'] * 100:.2f}%")
                print(f"Final recommendation score: {meal['final_score'] * 100:.2f}%")

                print("Available ingredients:",
                      ", ".join(meal["matched_ingredients"]) or "None")

                print("Missing ingredients:",
                      ", ".join(meal["missing_ingredients"]) or "None")

                print("-" * 50)

            print("\nTotal affordable meals:", len(recommendations))
            print("Recommendations displayed:", min(5, len(recommendations)))
    
    except ValueError as error:
        print("Error:", error)
