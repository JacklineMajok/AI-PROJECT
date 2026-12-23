import unittest
from recommender import load_meals, recommend_meals, validate_preferences

class RecommendationTests(unittest.TestCase):
    def test_dataset(self):
        self.assertEqual(len(load_meals()), 30)
    def test_budget_and_ranking(self):
        for budget in [1, 10, 15, 20, 25, 30, 50]:
            with self.subTest(budget=budget):
                rows = recommend_meals(load_meals(), budget, ['rice','egg'], 'any','any')
                self.assertTrue(all(r['estimated_cost'] <= budget for r in rows))
                scores = [r['final_score'] for r in rows]
                self.assertEqual(scores, sorted(scores, reverse=True))
                self.assertTrue(all(0 <= x <= 1 for x in scores))
    def test_invalid_preference(self):
        with self.assertRaises(ValueError):
            validate_preferences('invalid','any')
    def test_ingredient_partition(self):
        for r in recommend_meals(load_meals(),100,['rice','egg'],'any','any'):
            self.assertFalse(set(r['matched_ingredients']) & set(r['missing_ingredients']))
            self.assertEqual(set(r['matched_ingredients']) | set(r['missing_ingredients']), {x.strip().lower() for x in r['ingredients'].split(';') if x.strip()})
