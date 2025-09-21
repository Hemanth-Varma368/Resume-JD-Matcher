import streamlit as st
import requests

# Backend API URL
API_URL = "http://localhost:8000"

st.set_page_config(page_title="Resume–JD Matcher", layout="centered")
st.title("📄 Resume–JD Matcher — MVP")

# ------------------------
# Upload Job Description
# ------------------------
st.header("Upload Job Description")

role_title = st.text_input("Role Title")
jd_text = st.text_area("Paste JD text (optional)")
jd_file = st.file_uploader("JD File (PDF/DOCX)", type=["pdf", "docx"])

if st.button("Save Job Description"):
    files = {"jd_file": jd_file} if jd_file else {}
    data = {"role_title": role_title, "jd_text": jd_text}
    response = requests.post(f"{API_URL}/upload_jd", data=data, files=files)
    if response.status_code == 200:
        job_id = response.json()['job_id']
        st.success(f"✅ JD Uploaded — Job ID: {job_id}")
    else:
        st.error("❌ Failed to upload JD")

st.divider()

# ------------------------
# Upload Resume
# ------------------------
st.header("Upload Resume")

student_id = st.text_input("Student ID")
resume_file = st.file_uploader("Resume File (PDF/DOCX)", type=["pdf", "docx"])

if st.button("Save Resume"):
    if not student_id:
        st.warning("⚠️ Please provide Student ID")
    else:
        files = {"resume_file": resume_file} if resume_file else {}
        data = {"student_id": student_id}
        response = requests.post(f"{API_URL}/upload_resume", data=data, files=files)
        if response.status_code == 200:
            resume_id = response.json()['resume_id']
            st.success(f"✅ Resume Uploaded — Resume ID: {resume_id}")
        else:
            st.error("❌ Failed to upload Resume")

st.divider()

# ------------------------
# Run Matching
# ------------------------
st.header("Run Matching")

# Fetch Job IDs and Resume IDs from backend
# Fetch Job IDs and Resume IDs from backend
try:
    job_response = requests.get(f"{API_URL}/jobs").json()
    resume_response = requests.get(f"{API_URL}/resumes").json()
    
    # Extract lists
    job_options = job_response.get("jobs", []) if isinstance(job_response, dict) else job_response
    resume_options = resume_response.get("resumes", []) if isinstance(resume_response, dict) else resume_response

except Exception as e:
    st.error(f"Failed to fetch Job/Resume list: {e}")
    job_options = []
    resume_options = []

job_id = st.selectbox(
    "Select Job",
    options=[j['job_id'] for j in job_options],
    format_func=lambda x: next((j['role_title'] for j in job_options if j['job_id'] == x), x)
)

resume_id = st.selectbox(
    "Select Resume",
    options=[r['resume_id'] for r in resume_options],
    format_func=lambda x: next((r['student_id'] for r in resume_options if r['resume_id'] == x), x)
)

if st.button("Run Matching"):
    if not job_id or not resume_id:
        st.warning("⚠️ Select both Job and Resume")
    else:
        response = requests.post(f"{API_URL}/match", json={"job_id": job_id, "resume_id": resume_id})
        if response.status_code == 200:
            result = response.json()
            
            # Custom formatted display
            st.subheader("📄 Matching Result")
            st.markdown(f"💡 **Extracted Skills from JD:** {result.get('jd_skills', [])}")
            st.markdown(f"✅ **Hard Match Skills:** {result.get('matched_skills', [])}")
            st.markdown(f"❌ **Missing Skills:** {result.get('missing_skills', [])}")
            st.markdown(f"📊 **Hard Score:** {result.get('keyword_score', 0)*100:.0f}")
            st.markdown(f"🔎 **Semantic Score:** {result.get('semantic_score', 0)*100:.0f}")
            st.markdown(f"📊 **Final Score:** {result.get('final_score', 0)}")
            
            verdict = result.get('verdict', 'Low')
            st.markdown(f"✅ **Verdict:** {verdict}")
            
            suggestions = result.get('suggestions', ["Focus on acquiring missing skills listed above."])
            st.markdown(f"💬 **Suggestions for improvement:**")
            for s in suggestions:
                st.markdown(f"- {s}")
        
        else:
            st.error(f"❌ Matching failed: {response.text}")

