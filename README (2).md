# Student Dropout and Academic Success Monitor

Group 25, SEN381. A Plotly Dash dashboard built from the UCI dataset "Predict Students' Dropout and Academic Success" (id 697, 4,424 students). Data is public and secondary, so it is committed to this repo.

**Live dashboard:** https://group25-student-dropout.onrender.com

## Run locally
```
python -m venv .venv
.venv\Scripts\activate        (Windows)  or  source .venv/bin/activate  (Mac/Linux)
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8050

## Deploy on Render
1. Push this folder to a public GitHub repository.
2. On render.com: New > Blueprint (uses render.yaml), or New > Web Service with Build command `pip install -r requirements.txt` and Start command `gunicorn app:server`.
3. Wait for the build, then open the onrender.com link. The free plan sleeps after 15 minutes without visitors; the first visit after that takes about a minute.
