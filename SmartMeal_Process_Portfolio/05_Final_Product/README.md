# SmartMeal final product (CS254, Team 03)

Source recovered from repository: https://github.com/JacklineMajok/AI-PROJECT
HEAD in supplied archive: 4f880defe9deaea60328bebc5e9898139aa41bd8 (6 December 2026).
The SmartMeal/ folder is an unchanged export of tracked application files. The original project README is inside it. Local virtual environments, databases, secrets and cache files were excluded. The database and a new secret are generated locally.

## Run locally (macOS or Linux)
Open the extracted portfolio in VS Code. In its terminal:
```bash
cd 05_Final_Product/SmartMeal
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000/ in Safari/Chrome, keep the terminal running. Register a test account, log in, enter a budget and ingredients, choose preferences and request recommendations. Use test credentials only. If already inside SmartMeal, skip the cd step. If Flask is missing, repeat the pip installation with the same environment's Python.

## Windows
From the SmartMeal directory, follow SmartMeal/README.md. Access the same local URL after the server starts.

## Testing
```bash
python -m unittest discover -s tests -v
```
On 22 December 2026, all seven recommendation tests passed against the supplied source. This confirms the tested engine behaviours, not the full browser or authentication flow. Flask was not installed in the inspection environment, so an end-to-end server run was not verified during portfolio assembly. Use original project README for manual checks. Existing evaluation CSVs contain 20 scenarios and 92 returned meals per method; 0 of 324 independent relevance labels are populated. Do not claim completed independent ratings or ten-user feedback.

## Report and recorded demo
Team03_CS254_FinalReport.docx is the supplied report, unchanged. Team03_CS254_FinalReport.pdf is its PDF export (cover + four body pages + references). Both still contain placeholders for the demo URL, accessible portfolio URL, and team contribution agreement. Correct the contribution table against verified work, confirm with both members, insert links and export the final PDF again before submission.

Demo URL: **not supplied**. Record the required unlisted YouTube video, insert its URL here, in Demo_Video_Link.txt and on the report cover. No video has been invented.

## Data and safety
See Data_Description.md. SmartMeal estimates food costs and recommends based on preferences; it is not medical or allergy advice. Local development server only, not production hosting. Review repository history and any previously exposed secrets or data before giving access.
