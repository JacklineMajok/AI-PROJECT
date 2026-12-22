# SmartMeal
Student meal recommendation application using Flask, SQLite and a weighted content-based recommendation algorithm. The dataset contains 30 meals. Scores combine ingredient match (50%), preference match (30%) and budget score (20%). Costs are estimates; preferences are not allergy safeguards.

## Windows setup
Open a terminal in the SmartMeal folder. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000/ and register or log in. Search for meals, save favourites from Results, and open Profile > Recommendation History. The database is created automatically. Previous searches made before history recording was added cannot be recovered.

## Phone testing
On a trusted private network only, stop the server and run:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --host=0.0.0.0 --port=5000
```

Use ipconfig to find the laptop IPv4 address and open http://YOUR-IP:5000/ on a phone connected to the same network. Keep the laptop running. Use test credentials only on unencrypted HTTP. Public hosting and offline operation are not implemented.

## Tests
From SmartMeal run `python -m unittest discover -s tests -v`. Manually verify registration, login, search, history, save/remove, and logout in a browser. Verify a second account cannot see the first account's records.

## GitHub
Copy this SmartMeal folder's contents into the existing SmartMeal folder in your cloned repository. Preserve .git, .venv and instance. Commit and push via GitHub Desktop. The included .gitignore excludes local secrets, databases and caches, but does not untrack files already committed. If instance files were tracked, remove them from tracking (`git rm -r --cached SmartMeal/instance` from repository root), rotate the secret key and address any exposed user data before sharing. Never publish the database. Keep a private backup of local data.

## macOS Setup Instructions

Open the terminal in the SmartMeal folder and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000/ in your browser.
Keep the terminal running while using the application.
