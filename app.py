
import streamlit as st
import pandas as pd
from pypdf import PdfReader
from io import BytesIO
from supabase import create_client
st.set_page_config(
    page_title="CareerBridge AI",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded"
)
@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = get_supabase()
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: #F5F7FB;
}
.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}
.hero {
    background: linear-gradient(120deg,#142B52,#315CA8);
    padding: 35px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
}
.hero p {
    color: #DCE7FA;
    font-size: 16px;
}
.metric {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E7EAF0;
}
.metric h2 {
    color: #244A83;
    margin: 5px 0;
}
.metric p {
    color: #68758A;
}
.job {
    background: white;
    border: 1px solid #E5EAF2;
    padding: 20px;
    border-radius: 14px;
    margin-bottom: 12px;
}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

if "applications" not in st.session_state:
    st.session_state.applications = []

if "jobs" not in st.session_state:
    st.session_state.jobs = [
        {"title": "Python Developer", "company": "Tech Solutions",
         "location": "Remote", "type": "Full-time"},
        {"title": "Web Developer", "company": "Digital Future",
         "location": "Yemen", "type": "Full-time"},
        {"title": "IT Support Specialist", "company": "Smart Systems",
         "location": "Hybrid", "type": "Part-time"},
    ]

if "role" not in st.session_state:
    st.session_state.role = "Job Seeker"

st.sidebar.markdown("# 🌉 CareerBridge AI")
st.sidebar.caption("Your intelligent career companion")
st.sidebar.divider()

role = st.sidebar.selectbox(
    "Account type",
    ["Job Seeker", "Company"],
    index=0 if st.session_state.role == "Job Seeker" else 1
)
st.session_state.role = role

pages = (
    ["Dashboard", "Explore Jobs", "My Applications",
     "Resume Analysis", "Profile"]
    if role == "Job Seeker"
    else ["Dashboard", "Post a Job", "Manage Jobs", "Applicants"]
)

page = st.sidebar.radio("Navigation", pages)

st.sidebar.divider()
st.sidebar.caption("CareerBridge AI © 2026")
st.sidebar.caption("Built by Mohammed Saddam Al-Qafili")

if page == "Dashboard":
    st.markdown("""
    <div class="hero">
        <h1>Build Your Future With AI</h1>
        <p>Discover opportunities. Showcase your skills.
        Connect with the right employers.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        st.markdown(f"""
        <div class="metric">
        <p>Available Jobs</p>
        <h2>{len(st.session_state.jobs)}</h2>
        </div>""", unsafe_allow_html=True)

    with b:
        st.markdown(f"""
        <div class="metric">
        <p>My Applications</p>
        <h2>{len(st.session_state.applications)}</h2>
        </div>""", unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="metric">
        <p>Platform Status</p>
        <h2>Active</h2>
        </div>""", unsafe_allow_html=True)

    st.subheader("Recommended Opportunities")
    for job in st.session_state.jobs[:3]:
        st.markdown(f"""
        <div class="job">
        <b>{job['title']}</b><br>
        {job['company']} · {job['location']}
        </div>""", unsafe_allow_html=True)

elif page == "Explore Jobs":
    st.title("Explore Opportunities")
    keyword = st.text_input("Search jobs", placeholder="Python, Web, IT...")

    for i, job in enumerate(st.session_state.jobs):
        if keyword.lower() in job["title"].lower() or keyword.lower() in job["company"].lower():
            with st.container(border=True):
                st.subheader(job["title"])
                st.write(f"{job['company']} · {job['location']}")
                st.caption(job["type"])

                if st.button("Apply Now", key=f"apply_{i}"):
                    if job["title"] not in st.session_state.applications:
                        st.session_state.applications.append(job["title"])
                        st.success("Application submitted successfully!")
                    else:
                        st.info("You already applied for this job.")

elif page == "My Applications":
    st.title("My Applications")
    if st.session_state.applications:
        for item in st.session_state.applications:
            st.info(f"📄 {item} — Submitted")
    else:
        st.info("You have not submitted any applications yet.")

elif page == "Resume Analysis":
    st.title("AI Resume Analyzer")
    st.write("Upload your PDF resume to extract its text.")

    uploaded = st.file_uploader("Upload your resume", type=["pdf"])

    if uploaded:
        if st.button("Analyze Resume"):
            try:
                reader = PdfReader(BytesIO(uploaded.getvalue()))
                resume_text = "\n".join(
                    page.extract_text() or ""
                    for page in reader.pages
                )
                st.success("Resume text extracted successfully!")
                st.subheader("Extracted Content")
                st.text_area("Resume", resume_text, height=300)
                st.caption("This is the initial extraction stage. AI scoring and matching will be added later.")
            except Exception as e:
                st.error(f"Could not read PDF: {e}")

elif page == "Profile":
    st.title("My Profile")
    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    skills = st.text_area("Your Skills")

    if st.button("Save Profile"):
        st.success("Profile saved for this session.")

elif page == "Post a Job":
    st.title("Publish a New Opportunity")

    title = st.text_input("Job Title")
    company = st.text_input("Company Name")
    location = st.text_input("Location")
    job_type = st.selectbox("Employment Type",
                            ["Full-time", "Part-time", "Remote", "Internship"])
    description = st.text_area("Job Description")

    if st.button("Publish Job"):
        if title and company and location and description:
            st.session_state.jobs.append({
                "title": title,
                "company": company,
                "location": location,
                "type": job_type
            })
            st.success("Job published successfully!")
        else:
            st.warning("Please complete all fields.")

elif page == "Manage Jobs":
    st.title("Manage Company Jobs")
    for job in st.session_state.jobs:
        st.write(f"**{job['title']}** — {job['company']}")

elif page == "Applicants":
    st.title("Applicants")
    st.info("Applicant management will be connected to the database in a later stage.")

st.divider()
st.caption("CareerBridge AI | Connecting Talent With Opportunity")
