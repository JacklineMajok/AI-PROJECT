# SmartMeal Dataset

The meals.csv dataset contains 30 meal records used
by the recommendation engine.

## Dataset Fields

- meal_id: Unique meal identifier.
- meal_name: Name of the meal.
- country: Country of origin label.
- meal_type: Breakfast, lunch, dinner or snack.
- food_category: Dietary preference category.
- estimated_cost: Estimated meal cost in Ghana cedis.
- ingredients: Semicolon-separated ingredient list.

## Data Preprocessing

The recommendation engine standardises ingredient
names for comparison and converts estimated costs
into numerical values.

## Limitations

Meal prices are estimates. The dataset is primarily
Ghanaian and does not represent every African cuisine.
Food categories do not guarantee allergy safety.