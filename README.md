# SkillPath

SkillPath is an interactive career roadmap generator built as a Flask web app. Users register, choose a career goal, generate or open a roadmap, complete skills, earn XP, level up, and unlock achievements.

## Project Location

```text
C:\Users\ACER\Documents\Codex\2026-06-16\project-plan-skillpath-interactive-career-roadmap\SkillPath
```

## Tech Stack

Frontend:

- HTML with Jinja templates
- CSS custom properties, responsive grids, transitions, and animations
- Small JavaScript file for count-up numbers and landing-page particles
- Google Font: Inter

Backend:

- Python
- Flask
- Werkzeug password hashing
- Server-side sessions and route protection

Database:

- SQLite
- Direct SQL through Python's built-in `sqlite3`

AI:

- OpenAI Responses API through Python `urllib.request`
- Reads API key from `OPENAI_API_KEY`
- Reads optional model override from `OPENAI_MODEL`
- Uses structured JSON schema output for generated roadmaps
- Has a local Python fallback generator when no API key is set

## Main Features

- Landing page with animated premium UI
- Register, login, logout
- Dashboard with XP, level, streak, current goal, completed skills, and progress chart
- Career selection page with curated paths
- Custom AI roadmap generation form
- Interactive roadmap page with expandable skill nodes
- Skill completion tracking
- `+100 XP` per completed skill
- Level system based on XP
- Achievements:
  - First Skill Completed
  - 7 Day Streak
  - 50% Roadmap Complete
  - Roadmap Master
- Dark and light theme switcher

## File Structure

```text
SkillPath/
├── app.py
├── database.db
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── careers.html
│   └── roadmap.html
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
└── database/
```

## Run The Project

From PowerShell:

```powershell
cd C:\Users\ACER\Documents\Codex\2026-06-16\project-plan-skillpath-interactive-career-roadmap\SkillPath
.\.venv\Scripts\python app.py
```

Open:

```text
http://127.0.0.1:5000/
```

If you need to recreate the virtual environment:

```powershell
cd C:\Users\ACER\Documents\Codex\2026-06-16\project-plan-skillpath-interactive-career-roadmap\SkillPath
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

## Add Your OpenAI API Key

1. Create or open your OpenAI Platform account.
2. Go to the API keys page:

```text
https://platform.openai.com/api-keys
```

3. Create a new API key.
4. Copy it once and keep it private.
5. In PowerShell, set it for your Windows user:

```powershell
setx OPENAI_API_KEY "paste_your_key_here"
```

6. Close and reopen PowerShell.
7. Start the app again:

```powershell
cd C:\Users\ACER\Documents\Codex\2026-06-16\project-plan-skillpath-interactive-career-roadmap\SkillPath
.\.venv\Scripts\python app.py
```

8. Log in, open Careers, type a custom goal like `Cloud Security Engineer`, and click Generate.

For the current PowerShell window only, you can use:

```powershell
$env:OPENAI_API_KEY="paste_your_key_here"
.\.venv\Scripts\python app.py
```

Optional model override:

```powershell
$env:OPENAI_MODEL="gpt-4.1"
```

## Database Tables

`users`

- id
- username
- email
- password
- level
- xp
- selected_career_id
- streak_days
- last_active
- created_at

`careers`

- id
- career_name
- summary
- generated
- created_at

`skills`

- id
- career_id
- skill_name
- description
- duration
- topics
- resources
- position

`user_progress`

- id
- user_id
- skill_id
- completed
- completed_at

`achievements`

- id
- code
- title
- description
- icon

`user_achievements`

- id
- user_id
- achievement_id
- unlocked_at

## What Was Customized From The Original Plan

- Kept Python/Flask as the main logic layer.
- Used minimal JavaScript only for visual polish.
- Added generated roadmap support through OpenAI API plus a local fallback.
- Expanded the database to support selected goals, streaks, generated careers, and achievements.
- Replaced the three-theme setup with only dark and light mode.
- Upgraded the UI with stronger hero design, premium cards, better roadmap nodes, and responsive layouts.

## Notes

- `database.db` is created automatically when the app starts.
- If `OPENAI_API_KEY` is missing, custom roadmap generation still works using local Python logic.
- Keep API keys out of code and Git.
