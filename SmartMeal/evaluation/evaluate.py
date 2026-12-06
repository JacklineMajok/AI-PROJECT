"""Generate blinded top-five candidates for independent relevance ratings."""
import csv, random, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from recommender import load_meals, recommend_meals, PRIORITIES
ROOT=Path(__file__).parent
MEALS=load_meals()
SCENARIOS=[(b, i, t, c) for b in (10,15,20,25,40) for i,t,c in [(['rice','egg','onion'],'lunch','fish'),(['bread','egg','milk'],'breakfast','any'),(['tomato','onion','beans'],'dinner','vegetarian'),([], 'snack','any')]]
def generate():
    rng=random.Random(254)
    with (ROOT/'ratings.csv').open('w',newline='',encoding='utf-8') as f, (ROOT/'rankings.csv').open('w',newline='',encoding='utf-8') as g:
        w=csv.writer(f); r=csv.writer(g)
        w.writerow(['scenario','budget','ingredients','meal_type','category','meal_id','meal_name','cost','required_ingredients','meal_types','food_category','relevance_0_or_1'])
        r.writerow(['scenario','method','rank','meal_id'])
        for n,(b,i,t,c) in enumerate(SCENARIOS,1):
            eligible=[m for m in MEALS if m['estimated_cost']<=b]
            methods={'random':rng.sample(eligible,min(5,len(eligible))), 'budget_only':sorted(eligible,key=lambda m:m['estimated_cost'])[:5]}
            for p in PRIORITIES: methods[p]=recommend_meals(MEALS,b,i,t,c,p)[:5]
            for method,rows in methods.items():
                for rank,m in enumerate(rows,1): r.writerow([n,method,rank,m['meal_id']])
            for m in eligible: w.writerow([n,b,', '.join(i),t,c,m['meal_id'],m['meal_name'],m['estimated_cost'],m['ingredients'],m['meal_type'],m['food_category'],''])
def score():
    with (ROOT/'ratings.csv').open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
    if any(x['relevance_0_or_1'] not in ('0','1') for x in rows): raise SystemExit('Complete all independent relevance labels first.')
    labels={(x['scenario'],x['meal_id']):int(x['relevance_0_or_1']) for x in rows}
    with (ROOT/'rankings.csv').open(encoding='utf-8') as f: ranks=list(csv.DictReader(f))
    for method in sorted({x['method'] for x in ranks}):
        values=[]
        for n in range(1,21):
            selected=[x for x in ranks if x['method']==method and int(x['scenario'])==n]
            if selected: values.append(sum(labels[x['scenario'],x['meal_id']] for x in selected)/len(selected))
        print(method, 'mean relevance among returned top-five:',round(sum(values)/len(values),4), 'scenarios with results:',len(values))
if __name__=='__main__':
    if '--score' in sys.argv: score()
    elif (ROOT/'ratings.csv').exists(): raise SystemExit('Ratings file exists; refusing to overwrite.')
    else: generate()
