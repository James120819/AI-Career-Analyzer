from flask import Flask, render_template, request, jsonify
import json
import os
from database import initialize_db, get_connection, get_recent_history, clear_history
app = Flask(__name__)

initialize_db()
# Load roles from roles.json 
base_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(base_dir, "roles.json"), "r") as f:
    roles = json.load(f)

def build_skill_gap_plan(missing_skills):
    plan = []
    for skill in missing_skills:
        s = (skill or "").strip().lower()

        if s in ["sql", "postgresql", "mysql", "sqlite"]:
            plan.append({
                "skill": skill,
                "steps": [
                    "Learn SELECT / WHERE / JOINT basics",
                    "Practice 10 queries on a sample dataset",
                    "Build a small dashboard or report from a database"
                ]
            })
        elif s == "python":
            plan.append({
                "skill": skill,
                "steps": [
                    "Review lists, dictonaries, and functions",
                    "Practice reading/writing JSON or CSV files",
                    "Build a small data-cleaning script"
                ]
            })
        elif s == "excel":
            plan.append({
                "skill": skill,
                "steps": [
                    "Learn formulas (SUMIF, XLOOKUP)",
                    "Practice PivotTables",
                    "Create a KPI tracking sheet"
                ]
            })
        else:
            plan.append({
                "skill": skill,
                "steps": [
                    "Learn the fundamentals",
                    "Follow a short tutorial",
                    "Apply it in a mini project"
                ]
            })
    return plan

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json() or {}
    user_skills = [s.strip().lower() for s in data.get("skills", []) if s.strip()]
    results = []
    for role in roles:
        role_skills = [s.lower() for s in role.get("skills", [])]
        match_score = len(set(user_skills) & set(role_skills))
        missing_skills = list(set(role_skills) - set(user_skills))
        results.append({
            "role": role.get("title", ""),
            "salary": role.get("salary", ""),
            "match_score": match_score,
            "missing_skills": missing_skills,
            "skill_gap_plan": build_skill_gap_plan(missing_skills)
        })
    results = sorted(results, key=lambda r: r["match_score"], reverse=True)
    top_results = results[:5]
    
    best_role = top_results[0]["role"] if top_results else "N/A"
    best_match = top_results[0]["match_score"] if top_results else 0
    best_missing = top_results[0]["missing_skills"] if top_results else []

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO analysis_runs (role, user_skills, match_score, missing_skills)
            VALUES (?, ?, ?, ?)
            """,
            (
                best_role,
                ", ".join(user_skills),
                int(best_match),
                json.dumps(best_missing),
            ),
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print("DB INSERT ERROR:", e)
    return jsonify(top_results)

@app.route("/history", methods=["GET"])
def history():
    limit = request.args.get("limit", default=10, type=int)
    limit = max(1, min(limit, 100))
    return jsonify(get_recent_history(limit))

@app.route("/history/clear", methods=["POST"])
def history_clear():
    clear_history()
    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)