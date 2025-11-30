import streamlit as st
import re
from collections import Counter #counts how many times each word appears.

st.title("Simple ATS Resume Checker (MVP)")

st.write("Paste your resume and job description below to get a quick ATS-style score.")

resume_text = st.text_area("Paste your RESUME text here", height=200)
jd_text = st.text_area("Paste the JOB DESCRIPTION here", height=200)

def clean_text(t):
    t = t.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def keyword_score(resume, jd):
    resume_words = clean_text(resume).split()
    jd_words = clean_text(jd).split()

    jd_counts = Counter(jd_words)
    important = {w for w, c in jd_counts.items() if c >= 2 and len(w) > 3}

    if not important:
        important = {w for w in jd_words if len(w) > 4}

    resume_set = set(resume_words)

    matched = [w for w in important if w in resume_set]
    if not important:
        return 0, [], []

    score = int(len(matched) / len(important) * 100)
    missing = sorted(list(important - set(matched)))
    matched = sorted(matched)

    return score, matched, missing

def basic_structure_flags(resume):
    text = resume.lower()
    checks = {
        "has_education": "education" in text,
        "has_experience": "experience" in text or "work history" in text,
        "has_skills": "skills" in text,
        "length_ok": 400 <= len(text) <= 5000,
    }
    return checks

if st.button("Check my Resume"):
    if not resume_text or not jd_text:
        st.warning("Please paste both resume and job description.")
    else:
        score, matched, missing = keyword_score(resume_text, jd_text)
        flags = basic_structure_flags(resume_text)

        st.subheader(f"ATS Match Score: {score}/100")

        st.markdown("** Matching important keywords:**")
        st.write(", ".join(matched) if matched else "No matching keywords found.")

        st.markdown("** Missing important keywords from JD:**")
        st.write(", ".join(missing) if missing else "None! Good coverage.")

        st.subheader(" Basic Resume Checks")
        st.write(f"• Education section: {'✅' if flags['has_education'] else '❌ Missing'}")
        st.write(f"• Experience section: {'✅' if flags['has_experience'] else '❌ Missing'}")
        st.write(f"• Skills section: {'✅' if flags['has_skills'] else '❌ Missing'}")
        st.write(f"• Length OK: {'✅' if flags['length_ok'] else '⚠️ Check length (1–2 pages ideal)'}")
