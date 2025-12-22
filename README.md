# AI Career & Skills Analyzer

An interactive web application that analyzes a user's current skill set and compares it against common tech roles to identify match scores, missing skills, salary ranges, and a personalized skill gap learning plan. 

# Features

- Analyze user entered skills against predefined career roles
- Matches score calculation based on overlapping skills
- Salary range estimates per role
- Missing skill identification
- Skill Gap Learning Plan with actionable next steps
- Recent search history with:
  - Adjustable result limits
  - Clear history functionality
- Real time frontend updates using Fetch API
- Persustent data storage using SQLite


# Tech Stack

- Python
- Flask
- SQLite

#Frontend
- HTML
- CSS
- JavaScript

# Project Structure

AI-Career-Analyzer
- static (Folder)
- style.css
- templates (Folder)
- index.html
  - .gitignore
- app.py
   - career_analyzer.db
   - database.py
- requirements.txt
- roles.json
- skills.json

# How It Works

1. User enters a list of skills
2. Backend compares skills against predefined career roles
3. App calculates:
   - Match score
   - Missing skills
   - Salary range
   - Skill gap learning plan
4. Results are displayed instantly
5. Searches are saved and can be reviewed or cleared

# Running the App Locally

1. Clone the respitory

 ```bash
git clone https://github.com/James120819/AI-Career-Analyzer.git
cd AI-Career-Analyzer

2. Install dependencies

 - pip install flask

3. Run the app

- python app.py

4. Open in browser

http://127.0.0.1:5000
