from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import requests, json, os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
CORS(app)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "granite-code:8b"

OUTPUT_DIR = "generated"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_curriculum(skill, level, semesters, hours):
    prompt = f"""
You are an expert computer science curriculum designer.

Create a coding-only curriculum.

Skill: {skill}
Level: {level}
Semesters: {semesters}
Weekly Hours: {hours}

STRICT JSON OUTPUT:

{{
  "program_name": "",
  "semesters": [
    {{
      "semester": 1,
      "courses": [
        {{
          "course_name": "",
          "credits": 4,
          "description": "",
          "topics": ["", "", "", ""]
        }}
      ]
    }}
  ],
  "capstone_project": ""
}}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.3
        }
    )

    try:
        return json.loads(response.json()["response"])
    except:
        return {
            "program_name": f"{skill} Coding Curriculum",
            "semesters": [],
            "capstone_project": f"{skill} Real-World Project"
        }


def create_pdf(data):
    filename = f"{OUTPUT_DIR}/curriculum_{datetime.now().timestamp()}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(data["program_name"], styles["Title"]))
    elements.append(Spacer(1, 20))

    for sem in data["semesters"]:
        elements.append(Paragraph(f"Semester {sem['semester']}", styles["Heading2"]))

        for course in sem["courses"]:
            elements.append(Paragraph(course["course_name"], styles["Heading3"]))
            elements.append(Paragraph(course["description"], styles["Normal"]))
            elements.append(Paragraph("Topics:", styles["Normal"]))

            for t in course["topics"]:
                elements.append(Paragraph(f"• {t}", styles["Normal"]))

            elements.append(Spacer(1, 10))

    elements.append(Paragraph("Capstone Project", styles["Heading2"]))
    elements.append(Paragraph(data["capstone_project"], styles["Normal"]))

    doc.build(elements)
    return filename


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/a
           pi/generate", methods=["POST"])
def generate():
    data = request.json
    result = generate_curriculum(
        data["skill"],
        data["level"],
        data["semesters"],
        data["hours"]
    )
    return jsonify(result)


@app.route("/download", methods=["POST"])
def download():
    data = request.json

    if not data or "program_name" not in data:
        return jsonify({"error": "Please generate curriculum first"}), 400

    file = create_pdf(data)
    return send_file(file, as_attachment=True)




if __name__ == "__main__":
    app.run(debug=True)
