import os
import mimetypes
import pdfplumber
import docx2txt
from tabulate import tabulate
import nltk_spacy

# ---------------------------
# Function to extract resume text (PDF/DOCX)
# ---------------------------
def extract_text(file_path):
    """Extract text from PDF or DOCX safely"""
    file_type, _ = mimetypes.guess_type(file_path)

    try:
        # Handle PDF
        if file_type == "application/pdf":
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text.lower()

        # Handle Word Documents
        elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            return docx2txt.process(file_path).lower()

        # Fallback for unsupported
        else:
            print(f"⚠️ Skipping unsupported file: {file_path}")
            return ""

    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return ""

# ---------------------------
# Resume text (PDF or DOCX)
# ---------------------------
resume_text = extract_text("data/resume/resume.pdf")
keywords_resume_spacy = nltk_spacy.spacy_keywords(resume_text)
# keywords_resume_nltk = nltk_spacy.nltk_keywords(resume_text)

print("=" * 50)
print("RESUME KEYWORDS")
print("=" * 50)
print(f"{len(keywords_resume_spacy)} SpaCy keywords: {keywords_resume_spacy}")
# print(f"{len(keywords_resume_nltk)} NLTK keywords: {keywords_resume_nltk}")
print("=" * 50)
print()

# ---------------------------
# Getting job descriptions from TXT files
# ---------------------------
job_descriptions = []
for file_name in sorted(os.listdir("data/jd/")):
    jd_file_name = os.path.join("data/jd/", file_name)

    if file_name.endswith(".txt"):  # Only read .txt files
        with open(jd_file_name, "r", encoding="utf-8") as f:
            jd_text = f.read().lower()
        job_descriptions.append({"filename": file_name, "text": jd_text})
    else:
        print(f"⚠️ Skipping non-txt JD: {file_name}")

# ---------------------------
# Processing job descriptions
# ---------------------------
similarities = []

for job_description in job_descriptions:
    # Matching by Cosine Similarity
    text = [resume_text, job_description["text"]]

    # Matching with SpaCy keywords
    keywords_jd = nltk_spacy.spacy_keywords(job_description["text"])
    keywords_matched_spacy = set(keywords_jd).intersection(keywords_resume_spacy)
    # percentage_spacy = len(keywords_matched_spacy) / len(keywords_resume_spacy) if keywords_resume_spacy else 0
    # percentage_spacy = (len(keywords_matched_spacy) / len(keywords_resume_spacy) +len(keywords_matched_spacy) / len(keywords_jd)) / 2

    # percentage_spacy = (0.7 * (len(keywords_matched_spacy) / len(keywords_resume_spacy)) + 0.3 * (len(keywords_matched_spacy) / len(keywords_jd)))

    precision = len(keywords_matched_spacy) / len(keywords_resume_spacy)   # resume coverage
    recall    = len(keywords_matched_spacy) / len(keywords_jd)             # JD coverage

    percentage_spacy = 2 * (precision * recall) / (precision + recall) if (precision + recall) else 0




    similarities.append([
        job_description["filename"],
        f"{percentage_spacy:.2%}",
    ])

# ---------------------------
# Print Results
# ---------------------------
print(tabulate(similarities, headers=[
    "File",
    "SpaCy %",
]))

