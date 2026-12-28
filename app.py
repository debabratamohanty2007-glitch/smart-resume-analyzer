from flask import Flask, render_template, request
import pymupdf
from docx import Document
import re
from database import init_db, save_analysis, get_history

app = Flask(__name__)
init_db()

ROLE_KEYWORDS = {


    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI",
        "Tableau", "Statistics", "Pandas"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Node.js", "Git", "SQL"
    ],

    "AI Engineer": [
        "Python", "Machine Learning", "NLP",
        "TensorFlow", "PyTorch", "Scikit-learn"
    ],

    "Cloud Engineer": [
        "AWS", "Azure", "Docker", "Kubernetes",
        "Linux", "Networking", "Terraform"
    ]
}
def analyze_keywords(text, role):
    keywords = ROLE_KEYWORDS.get(role, [])
    text = " ".join(text.lower().split())

    matched = []
    missing = []

    for keyword in keywords:
        pattern = r"\b" + re.escape(keyword.lower()) + r"\b"

        if re.search(pattern, text):
            matched.append(keyword)
        else:
            missing.append(keyword)

    score = round(len(matched) / len(keywords) * 100) if keywords else 0

    return matched, missing, score
def analyze_resume(text, missing):
    checks = {
        "Skills": r"(?im)^\s*(technical\s+)?skills\b",
        "Education": r"(?im)^\s*education\b",
        "Projects": r"(?im)^\s*(academic\s+|personal\s+)?projects\b",
        "Experience": r"(?im)^\s*(work\s+)?(experience|internships?)\b",
        "Contact": r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}"
    }

    resume_score = 0
    suggestions = []

    for section, pattern in checks.items():
        if re.search(pattern, text):
            resume_score += 20
        else:
            suggestions.append(
                f"Consider including clear {section} information."
            )

    for skill in missing:
        suggestions.append(
            f"Learn or highlight {skill} if relevant to your experience."
        )

    if not suggestions:
        suggestions.append(
            "Consider adding measurable project achievements."
        )

    return resume_score, suggestions

def extract_pdf(file):
    text = ""
    with pymupdf.open(stream=file.read(), filetype="pdf") as doc:
        for page in doc:
            text += page.get_text() + "\n"
    return text

def extract_docx(file):
    doc = Document(file.stream)
    text = ""

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    return text




@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get('resume')

    if not file or not file.filename:
        return "No file selected", 400

    filename = file.filename.lower()

    try:
        if filename.endswith('.pdf'):
            text = extract_pdf(file)

        elif filename.endswith('.docx'):
            text = extract_docx(file)

        else:
            return "Unsupported file format", 400

    except Exception:
        return "Unable to read the file", 400

    if not text.strip():
        return "No readable text found", 400

    role = request.form.get("role")

    if role not in ROLE_KEYWORDS:
        return "Invalid job role", 400

    matched, missing, score = analyze_keywords(text, role)
    resume_score, suggestions = analyze_resume(text, missing)
    save_analysis(role, resume_score, score)


    return render_template(
        "result.html",
        role=role,
        matched=matched,
        missing=missing,
        score=score,
        resume_score=resume_score,
        suggestions=suggestions
    )

@app.route("/history")
def history():
    records = get_history()
    return render_template("history.html", records=records)

if __name__ == "__main__":
    app.run()