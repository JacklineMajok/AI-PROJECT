import unittest
from recommender import load_meals, recommend_meals, PRIORITIES
class PriorityTests(unittest.TestCase):
    def test_weights(self):
        for p,(a,b,c) in PRIORITIES.items():
            rows=recommend_meals(load_meals(),25,['rice','egg'],'lunch','fish',p)
            self.assertTrue(rows)
            for m in rows:
                self.assertAlmostEqual(m['final_score'],a*m['ingredient_score']+b*m['preference_score']+c*m['budget_score'])
                self.assertLessEqual(m['estimated_cost'],25)
    def test_invalid(self):
        with self.assertRaises(ValueError): recommend_meals(load_meals(),25,[],'any','any','bad')
    def test_no_affordable(self):
        self.assertEqual(recommend_meals(load_meals(),0.01,[],'any','any'),[])
