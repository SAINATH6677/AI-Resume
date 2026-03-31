import re
import io
import pdfplumber
import docx
from typing import List, Dict
import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class ResumeEvaluator:
    def __init__(self):
        # ✅ Use smaller model for performance
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            raise Exception("spaCy model not installed. Run: python -m spacy download en_core_web_sm")

        # ✅ Lightweight & fast embedding model
        self.sbert_model = SentenceTransformer('all-MiniLM-L6-v2')

        # ✅ Centralized skill list
        self.tech_skills = {
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'django', 'flask', 'spring', 'sql', 'mongodb', 'postgresql', 'mysql',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'html', 'css', 'rest api', 'graphql', 'c++', 'c#', 'ruby', 'php',
            'swift', 'kotlin', 'ios', 'android', 'machine learning', 'ai',
            'deep learning', 'nlp', 'computer vision', 'data analysis',
            'tableau', 'power bi', 'excel', 'agile', 'scrum', 'jira',
            'selenium', 'terraform', 'ansible', 'linux', 'bash',
            'circleci', 'github actions'
        }

    # -------------------------------
    # 📄 FILE TEXT EXTRACTION
    # -------------------------------

    def extract_text_from_pdf(self, file_bytes) -> str:
        text = ""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            print(f"[ERROR] PDF parsing failed: {e}")
        return text

    def extract_text_from_docx(self, file_bytes) -> str:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            return "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            print(f"[ERROR] DOCX parsing failed: {e}")
            return ""

    def extract_text(self, file_bytes, filename) -> str:
        if filename.endswith(".pdf"):
            return self.extract_text_from_pdf(file_bytes)
        elif filename.endswith(".docx"):
            return self.extract_text_from_docx(file_bytes)
        else:
            try:
                return file_bytes.decode("utf-8", errors="ignore")
            except:
                return ""

    # -------------------------------
    # 🧠 FEATURE EXTRACTION
    # -------------------------------

    def extract_skills(self, text: str) -> List[str]:
        text = text.lower()
        found = set()

        for skill in self.tech_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', text):
                found.add(skill)

        # Optional: light NLP enhancement
        doc = self.nlp(text[:50000])
        for ent in doc.ents:
            if ent.label_ in ["ORG", "PRODUCT"] and len(ent.text.split()) <= 3:
                found.add(ent.text.lower())

        return list(found)

    def extract_experience(self, text: str) -> float:
        patterns = [
            r'(\d+)\+?\s*years',
            r'(\d+)\s*-\s*\d+\s*years',
        ]

        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return float(match.group(1))

        return 0.0

    def extract_education(self, text: str) -> List[str]:
        education_levels = [
            'phd', 'master', 'bachelor', 'b.tech', 'b.e', 'mba', 'diploma'
        ]

        text = text.lower()
        return [edu for edu in education_levels if edu in text]

    # -------------------------------
    # 🤖 SIMILARITY
    # -------------------------------

    def semantic_similarity(self, t1: str, t2: str) -> float:
        try:
            e1 = self.sbert_model.encode([t1[:1000]])
            e2 = self.sbert_model.encode([t2[:1000]])
            return float(cosine_similarity(e1, e2)[0][0] * 100)
        except Exception as e:
            print(f"[ERROR] Similarity failed: {e}")
            return 0.0

    # -------------------------------
    # 📊 MAIN EVALUATION
    # -------------------------------

    def evaluate(self, file_bytes, filename, job_description: str) -> Dict:

        # ✅ Extract text properly
        resume_text = self.extract_text(file_bytes, filename)

        if not resume_text:
            return {"error": "Could not extract text from resume"}

        # Features
        resume_skills = self.extract_skills(resume_text)
        job_skills = self.extract_skills(job_description)

        matched = list(set(resume_skills) & set(job_skills))
        missing = list(set(job_skills) - set(resume_skills))

        skill_score = (len(matched) / len(job_skills) * 100) if job_skills else 0

        sim_score = self.semantic_similarity(resume_text, job_description)

        resume_exp = self.extract_experience(resume_text)
        job_exp = self.extract_experience(job_description)

        exp_score = 100 if resume_exp >= job_exp else (resume_exp / job_exp * 100 if job_exp else 100)

        overall = (0.6 * skill_score + 0.3 * exp_score + 0.1 * sim_score)

        return {
            "overall_score": round(overall, 2),
            "skill_match": round(skill_score, 2),
            "experience_match": round(exp_score, 2),
            "semantic_similarity": round(sim_score, 2),
            "matched_skills": matched,
            "missing_skills": missing,
            "education": self.extract_education(resume_text),
            "suggestions": self.generate_suggestions(missing, resume_exp, job_exp)
        }

    # -------------------------------
    # 💡 SUGGESTIONS
    # -------------------------------

    def generate_suggestions(self, missing, resume_exp, job_exp):
        suggestions = []

        if missing:
            suggestions.append(f"Add missing skills: {', '.join(missing[:5])}")

        if resume_exp < job_exp:
            suggestions.append("Highlight more projects to compensate for experience gap")

        suggestions.append("Use metrics (numbers) in your resume")
        suggestions.append("Tailor resume to job description keywords")

        return suggestions