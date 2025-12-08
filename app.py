from flask import Flask, render_template, request, jsonify
import json
import os
app = Flask(__name__)
base_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(base_dir, "roles.json")) as f:
    roles = json.load(f)
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    user_skills = [s.strip().lower() for s in data.get("skills", [])]
    results = []
    for role in roles:
        role_skills = [s.lower() for s in role["skills"]]
        match_score = len(set(user_skills) & set(role_skills))
        missing_skills = list(set(role_skills) - set(user_skills))
        results.append({
            "role": role["title"],
            "salary": role["salary"],
            "match_score": match_score,
            "missing_skills": missing_skills
        })
    results = sorted(results, key=lambda r: r["match_score"], reverse=True)
    return jsonify(results[:5])
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
