from flask import Flask, render_template, request, jsonify
import json
import os
from database import initialize_db, get_connection
app = Flask(__name__)

initialize_db()
# Load roles from roles.json 
base_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(base_dir, "roles.json"), "r") as f:
    roles = json.load(f)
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
            "missing_skills": missing_skills
        })
    results = sorted(results, key=lambda r: r["match_score"], reverse=True)
    top_results = results[:5]
    
    # SQL INSERT 
    # Log the top result + the user's input skills
    try:
        best_role = top_results[0]["role"] if top_results else "N/A"
        best_match = top_results[0]["match_score"] if top_results else 0
        best_missing = top_results[0]["missing_skills"] if top_results else []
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
            )
        )
        conn.commit()
        conn.close()
    except Exception as e:
        
        print("DB insert failed:", e)
    return jsonify(top_results)

# A read endpoint so you can say you do SQL reads too
@app.route("/history", methods=["GET"])
def history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT role, user_skills, match_score, missing_skills, created_at
        FROM analysis_runs
        ORDER BY created_at DESC
        LIMIT 10
        """
    )
    rows = cur.fetchall()
    conn.close()
    history_list = []
    for r in rows:
        history_list.append({
            "role": r["role"],
            "user_skills": r["user_skills"],
            "match_score": r["match_score"],
            "missing_skills": r["missing_skills"],
            "created_at": r["created_at"]
        })
    return jsonify(history_list)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
