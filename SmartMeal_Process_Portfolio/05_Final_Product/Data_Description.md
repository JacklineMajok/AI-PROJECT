# SmartMeal data description

## Dataset
File: SmartMeal/data/meals.csv. Team-compiled meal research dataset according to the supplied final report; individual recipe sources and price collection records were not supplied, so no separate provenance is claimed. The verified final file contains 30 records (25 labelled Ghana, 5 labelled Various). Costs are estimates in Ghana cedis (GHS 8–40), not current market measurements; verify independently before relying on them.

| Field | Meaning |
|---|---|
| meal_id | Unique record identifier, e.g. M01 |
| meal_name | Display name of dish |
| country | Ghana or Various |
| meal_type | Breakfast, lunch, dinner or combinations including snack |
| food_category | Vegetarian, vegan, fish, chicken, mixed protein or meat |
| estimated_cost | Estimated full meal cost, numeric (GHS) |
| ingredients | Semicolon-separated required ingredients |

The raw CSV includes unused blank header columns; loader strips/ignores these and validates costs. Input matching uses normalised lowercase exact ingredient names. Categories and prices are estimates, not allergy or nutritional safeguards.

## Evaluation data
SmartMeal/evaluation/rankings.csv: top-ranked candidates for 20 scenarios and five methods (460 rankings total; 92 per method).
SmartMeal/evaluation/ratings.csv: 324 candidate rows with independent relevance rating field; all labels blank as supplied. These are templates, not completed human ratings. Evaluation README describes how to collect independent labels and 10-user feedback.

## Limitations
Small predominantly Ghanaian dataset; no demonstrated current price survey, portion-size standard, allergy validation or expanded 40-meal dataset. Geography and cost coverage are not representative of all African students.
