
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

# -------------------- LANGUAGE --------------------

if "lang" not in st.session_state:
    st.session_state.lang = "ar"

LANG = {
    "ar": {
        "name": "العربية", "welcome": "مستقبلك المهني يبدأ هنا",
        "subtitle": "منصة ذكية تربط المواهب بالفرص المناسبة",
        "login": "تسجيل الدخول", "signup": "إنشاء حساب",
        "email": "البريد الإلكتروني", "password": "كلمة المرور",
        "full_name": "الاسم الكامل", "role": "نوع الحساب",
        "seeker": "باحث عن عمل", "company": "شركة",
        "logout": "تسجيل الخروج", "dashboard": "الرئيسية",
        "jobs": "استكشاف الوظائف", "applications": "طلباتي",
        "resume": "السيرة الذاتية", "profile": "ملفي الشخصي",
        "post": "نشر وظيفة", "manage": "إدارة الوظائف",
        "applicants": "المتقدمون", "company_name": "اسم الشركة",
        "phone": "رقم الهاتف", "location": "الموقع",
        "headline": "المسمى المهني", "bio": "نبذة عنك",
        "save": "حفظ التغييرات", "search": "ابحث عن وظيفة",
        "apply": "تقدم للوظيفة", "description": "وصف الوظيفة",
        "title": "المسمى الوظيفي", "type": "نوع العمل",
        "workplace": "نظام العمل", "experience": "الخبرة المطلوبة",
        "publish": "نشر الوظيفة", "salary": "الراتب",
        "no_jobs": "لا توجد وظائف متاحة حاليًا",
        "success": "تمت العملية بنجاح",
        "error": "حدث خطأ", "pending": "قيد المراجعة",
        "status": "الحالة", "cover": "رسالة التقديم",
        "upload": "ارفع سيرتك الذاتية PDF",
        "analyze": "استخراج بيانات السيرة الذاتية",
        "register_first": "أنشئ حسابًا أو سجل الدخول للمتابعة",
        "company_setup": "إعداد ملف الشركة",
        "website": "الموقع الإلكتروني",
        "industry": "مجال الشركة",
        "about": "عن الشركة",
        "create_company": "إنشاء ملف الشركة",
        "verification": "حالة التحقق",
        "no_applications": "لا توجد طلبات تقديم حتى الآن",
        "choose": "اختر",
        "remote": "عن بُعد",
        "onsite": "من مقر الشركة",
        "hybrid": "هجين",
        "fulltime": "دوام كامل",
        "parttime": "دوام جزئي",
        "internship": "تدريب",
        "entry": "مبتدئ",
        "mid": "متوسط",
        "senior": "خبير",
        "hero_button": "اكتشف الفرص",
        "account_exists": "لديك حساب بالفعل؟",
        "no_account": "ليس لديك حساب؟",
        "password_help": "استخدم كلمة مرور قوية لا تقل عن 8 أحرف",
        "empty": "يرجى إكمال الحقول المطلوبة",
        "no_company": "أنشئ ملف شركتك أولًا من قسم إعداد الشركة",
        "company_section": "إعداد الشركة",
        "active": "نشط",
        "available": "الوظائف المتاحة",
        "my_apps": "طلباتي",
        "company_jobs": "وظائفي",
        "applicants_count": "المتقدمون",
        "no_profile": "لم يتم العثور على ملفك الشخصي",
        "language": "اللغة",
        "intro": "بوابتك نحو مستقبل مهني أفضل",
        "resume_note": "يتم استخراج النص من الملف حاليًا. حفظ الملفات في التخزين السحابي سيُضاف في مرحلة لاحقة."
    },
    "en": {
        "name": "English", "welcome": "Your Career Starts Here",
        "subtitle": "An intelligent platform connecting talent with opportunity",
        "login": "Login", "signup": "Create Account",
        "email": "Email Address", "password": "Password",
        "full_name": "Full Name", "role": "Account Type",
        "seeker": "Job Seeker", "company": "Company",
        "logout": "Logout", "dashboard": "Dashboard",
        "jobs": "Explore Jobs", "applications": "My Applications",
        "resume": "Resume", "profile": "My Profile",
        "post": "Post a Job", "manage": "Manage Jobs",
        "applicants": "Applicants", "company_name": "Company Name",
        "phone": "Phone", "location": "Location",
        "headline": "Professional Headline", "bio": "About You",
        "save": "Save Changes", "search": "Search jobs",
        "apply": "Apply Now", "description": "Job Description",
        "title": "Job Title", "type": "Employment Type",
        "workplace": "Workplace Type", "experience": "Experience Level",
        "publish": "Publish Job", "salary": "Salary",
        "no_jobs": "No jobs available right now",
        "success": "Operation completed successfully",
        "error": "An error occurred", "pending": "Pending",
        "status": "Status", "cover": "Cover Letter",
        "upload": "Upload your PDF resume",
        "analyze": "Extract Resume Text",
        "register_first": "Create an account or log in to continue",
        "company_setup": "Company Profile Setup",
        "website": "Website", "industry": "Industry",
        "about": "About the Company",
        "create_company": "Create Company Profile",
        "verification": "Verification Status",
        "no_applications": "No applications yet",
        "choose": "Choose",
        "remote": "Remote", "onsite": "On-site", "hybrid": "Hybrid",
        "fulltime": "Full-time", "parttime": "Part-time",
        "internship": "Internship",
        "entry": "Entry Level", "mid": "Mid Level", "senior": "Senior",
        "hero_button": "Explore Opportunities",
        "account_exists": "Already have an account?",
        "no_account": "Don't have an account?",
        "password_help": "Use a strong password of at least 8 characters",
        "empty": "Please complete the required fields",
        "no_company": "Create your company profile first",
        "company_section": "Company Setup",
        "active": "Active", "available": "Available Jobs",
        "my_apps": "My Applications", "company_jobs": "My Jobs",
        "applicants_count": "Applicants",
        "no_profile": "Your profile was not found",
        "language": "Language",
        "intro": "Your gateway to a better career",
        "resume_note": "Text is extracted from the PDF for now. Cloud file storage will be added in a later stage."
    }
}

t = LANG[st.session_state.lang]

# -------------------- DESIGN --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #F4F7FC;
}
html, body, [class*="css"] {
    font-family: 'Cairo', 'Inter', sans-serif;
}
.block-container {
    max-width: 1200px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}
section[data-testid="stSidebar"] {
    background: #102443;
}
section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}
.hero {
    background: linear-gradient(120deg, #102443, #2457A6);
    padding: 35px;
    border-radius: 22px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 12px 30px rgba(20,50,90,.12);
}
.hero h1 {
    color: white !important;
    font-size: 34px;
    font-weight: 800;
}
.hero p {
    color: #DCE8FA;
    font-size: 16px;
}
.metric {
    background: white;
    padding: 22px;
    border: 1px solid #E4EAF3;
    border-radius: 17px;
    box-shadow: 0 4px 14px rgba(20,50,90,.04);
}
.metric h2 {
    color: #2457A6;
    font-size: 30px;
}
.metric p {
    color: #68758A;
}
.stButton > button {
    border-radius: 11px;
    border: 0;
    background: #2457A6;
    color: white;
    font-weight: 700;
    min-height: 42px;
}
.stButton > button:hover {
    background: #173E7D;
    color: white;
}
div[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 17px;
    border: 1px solid #E4EAF3;
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    border-radius: 10px;
}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# -------------------- DATABASE --------------------

def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

try:
    supabase = get_supabase()
    if st.session_state.get("access_token"):
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
except Exception:
    supabase = None

def db_error(error):
    st.error(f"{t['error']}: {str(error)}")

def get_user():
    if not supabase or not st.session_state.get("access_token"):
        return None
    try:
        result = supabase.auth.get_user()
        return result.user
    except Exception:
        return None

user = get_user()

# -------------------- LANGUAGE CONTROL --------------------

with st.sidebar:
    st.markdown("# 🌉 CareerBridge AI")
    st.caption(t["intro"])
    selected_language = st.selectbox(
        t["language"],
        ["العربية", "English"],
        index=0 if st.session_state.lang == "ar" else 1
    )
    new_lang = "ar" if selected_language == "العربية" else "en"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

# -------------------- AUTHENTICATION --------------------

if not user:
    st.markdown(f"""
    <div class="hero">
        <h1>🌉 CareerBridge AI</h1>
        <h2>{t['welcome']}</h2>
        <p>{t['subtitle']}</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs([t["login"], t["signup"]])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input(t["email"])
            password = st.text_input(t["password"], type="password")
            login_button = st.form_submit_button(t["login"], use_container_width=True)

        if login_button:
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })
                st.session_state.access_token = response.session.access_token
                st.session_state.refresh_token = response.session.refresh_token
                st.success(t["success"])
                st.rerun()
            except Exception as e:
                db_error(e)

    with signup_tab:
        with st.form("signup_form"):
            full_name = st.text_input(t["full_name"])
            email = st.text_input(t["email"])
            password = st.text_input(t["password"], type="password")
            account_role = st.selectbox(
                t["role"], [t["seeker"], t["company"]]
            )
            signup_button = st.form_submit_button(
                t["signup"], use_container_width=True
            )

        if signup_button:
            if not full_name or not email or len(password) < 8:
                st.warning(t["empty"] + " — " + t["password_help"])
            else:
                role_value = "Job Seeker" if account_role == t["seeker"] else "Company"
                try:
                    response = supabase.auth.sign_up({
                        "email": email,
                        "password": password,
                        "options": {
                            "data": {
                                "full_name": full_name,
                                "role": role_value
                            }
                        }
                    })
                    if response.session:
                        st.session_state.access_token = response.session.access_token
                        st.session_state.refresh_token = response.session.refresh_token
                        st.success(t["success"])
                        st.rerun()
                    else:
                        st.info(
                            "تم إنشاء الحساب. تحقق من بريدك الإلكتروني لتأكيد التسجيل، ثم سجل الدخول."
                            if st.session_state.lang == "ar"
                            else "Account created. Check your email to confirm, then log in."
                        )
                except Exception as e:
                    db_error(e)

    st.stop()

# -------------------- USER PROFILE --------------------

try:
    profile_result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user.id)
        .maybe_single()
        .execute()
    )
    profile = profile_result.data
except Exception as e:
    profile = None
    db_error(e)

if not profile:
    st.error(t["no_profile"])
    st.stop()

role = profile.get("role", "Job Seeker")
is_company = role == "Company"

# -------------------- SIDEBAR NAVIGATION --------------------

with st.sidebar:
    st.divider()
    st.write(f"👤 {profile.get('full_name') or user.email}")
    st.caption(user.email)

    if is_company:
        pages = [
            t["dashboard"], t["company_section"],
            t["post"], t["manage"], t["applicants"]
        ]
    else:
        pages = [
            t["dashboard"], t["jobs"], t["applications"],
            t["resume"], t["profile"]
        ]

    page = st.radio("Navigation", pages)

    st.divider()
    if st.button(t["logout"], use_container_width=True):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        for key in ["access_token", "refresh_token"]:
            st.session_state.pop(key, None)
        st.rerun()

# -------------------- COMPANY DATA --------------------

company_data = None
if is_company:
    try:
        company_result = (
            supabase.table("companies")
            .select("*")
            .eq("owner_id", user.id)
            .limit(1)
            .execute()
        )
        if company_result.data:
            company_data = company_result.data[0]
    except Exception as e:
        db_error(e)

# -------------------- DASHBOARD --------------------

if page == t["dashboard"]:
    st.markdown(f"""
    <div class="hero">
        <h1>🌉 {t['welcome']}</h1>
        <p>{t['subtitle']}</p>
    </div>
    """, unsafe_allow_html=True)

    if is_company:
        if not company_data:
            st.warning(t["no_company"])
        else:
            try:
                jobs_data = (
                    supabase.table("jobs")
                    .select("*")
                    .eq("company_id", company_data["id"])
                    .execute().data or []
                )
                job_ids = [j["id"] for j in jobs_data]
                apps_data = []
                if job_ids:
                    apps_data = (
                        supabase.table("applications")
                        .select("*")
                        .in_("job_id", job_ids)
                        .execute().data or []
                    )
                a, b = st.columns(2)
                a.markdown(
                    f'<div class="metric"><p>{t["company_jobs"]}</p><h2>{len(jobs_data)}</h2></div>',
                    unsafe_allow_html=True
                )
                b.markdown(
                    f'<div class="metric"><p>{t["applicants_count"]}</p><h2>{len(apps_data)}</h2></div>',
                    unsafe_allow_html=True
                )
            except Exception as e:
                db_error(e)
    else:
        try:
            jobs_data = (
                supabase.table("jobs")
                .select("*")
                .eq("status", "published")
                .execute().data or []
            )
            apps_data = (
                supabase.table("applications")
                .select("*")
                .eq("applicant_id", user.id)
                .execute().data or []
            )
            a, b, c = st.columns(3)
            a.markdown(
                f'<div class="metric"><p>{t["available"]}</p><h2>{len(jobs_data)}</h2></div>',
                unsafe_allow_html=True
            )
            b.markdown(
                f'<div class="metric"><p>{t["my_apps"]}</p><h2>{len(apps_data)}</h2></div>',
                unsafe_allow_html=True
            )
            c.markdown(
                f'<div class="metric"><p>{t["active"]}</p><h2>✓</h2></div>',
                unsafe_allow_html=True
            )
            st.subheader(t["jobs"])
            for job in jobs_data[:4]:
                with st.container(border=True):
                    st.subheader(job["title"])
                    st.write(job.get("location") or "")
                    st.caption(job.get("employment_type") or "")
        except Exception as e:
            db_error(e)

# -------------------- COMPANY PROFILE --------------------

elif page == t["company_section"]:
    st.title(t["company_setup"])
    with st.form("company_form"):
        name = st.text_input(
            t["company_name"],
            value=company_data.get("name", "") if company_data else ""
        )
        website = st.text_input(
            t["website"],
            value=company_data.get("website", "") if company_data else ""
        )
        industry = st.text_input(
            t["industry"],
            value=company_data.get("industry", "") if company_data else ""
        )
        location = st.text_input(
            t["location"],
            value=company_data.get("location", "") if company_data else ""
        )
        description = st.text_area(
            t["about"],
            value=company_data.get("description", "") if company_data else ""
        )
        save_company = st.form_submit_button(t["create_company"])

    if save_company:
        if not name:
            st.warning(t["empty"])
        else:
            payload = {
                "owner_id": user.id,
                "name": name,
                "website": website or None,
                "industry": industry or None,
                "location": location or None,
                "description": description or None,
                "verification_status": "pending"
            }
            try:
                if company_data:
                    supabase.table("companies").update(payload).eq(
                        "id", company_data["id"]
                    ).execute()
                else:
                    supabase.table("companies").insert(payload).execute()
                st.success(t["success"])
                st.rerun()
            except Exception as e:
                db_error(e)

    if company_data:
        st.info(
            f'{t["verification"]}: {company_data.get("verification_status", "pending")}'
        )

# -------------------- EXPLORE JOBS --------------------

elif page == t["jobs"]:
    st.title(t["jobs"])
    keyword = st.text_input(t["search"])

    try:
        result = (
            supabase.table("jobs")
            .select("*")
            .eq("status", "published")
            .order("created_at", desc=True)
            .execute()
        )
        jobs_data = result.data or []

        for job in jobs_data:
            if keyword.lower() not in (
                job["title"] + " " +
                (job.get("description") or "") + " " +
                (job.get("location") or "")
            ).lower():
                continue

            with st.container(border=True):
                st.subheader(job["title"])
                st.write(job.get("location") or "")
                st.caption(
                    f'{job.get("employment_type") or ""} · {job.get("workplace_type") or ""}'
                )
                st.write(job["description"])
                with st.form(f'apply_{job["id"]}'):
                    cover = st.text_area(t["cover"])
                    apply_button = st.form_submit_button(t["apply"])
                if apply_button:
                    try:
                        supabase.table("applications").insert({
                            "job_id": job["id"],
                            "applicant_id": user.id,
                            "cover_letter": cover or None,
                            "status": "pending"
                        }).execute()
                        st.success(t["success"])
                    except Exception as e:
                        db_error(e)

        if not jobs_data:
            st.info(t["no_jobs"])
    except Exception as e:
        db_error(e)

# -------------------- MY APPLICATIONS --------------------

elif page == t["applications"]:
    st.title(t["applications"])
    try:
        result = (
            supabase.table("applications")
            .select("*, jobs(title, location)")
            .eq("applicant_id", user.id)
            .order("created_at", desc=True)
            .execute()
        )
        apps = result.data or []
        if apps:
            for app in apps:
                job_info = app.get("jobs") or {}
                with st.container(border=True):
                    st.subheader(job_info.get("title", "Job"))
                    st.write(job_info.get("location") or "")
                    st.caption(
                        f'{t["status"]}: {app.get("status", "")}'
                    )
        else:
            st.info(t["no_applications"])
    except Exception as e:
        db_error(e)

# -------------------- RESUME --------------------

elif page == t["resume"]:
    st.title(t["resume"])
    st.write(t["resume_note"])
    uploaded = st.file_uploader(t["upload"], type=["pdf"])

    if uploaded and st.button(t["analyze"]):
        try:
            reader = PdfReader(BytesIO(uploaded.getvalue()))
            resume_text = "\n".join(
                p.extract_text() or "" for p in reader.pages
            )
            st.session_state.resume_text = resume_text
            st.success(t["success"])
            st.text_area(
                "Resume Text",
                resume_text,
                height=300
            )
        except Exception as e:
            db_error(e)

# -------------------- PROFILE --------------------

elif page == t["profile"]:
    st.title(t["profile"])
    with st.form("profile_form"):
        full_name = st.text_input(
            t["full_name"], value=profile.get("full_name") or ""
        )
        phone = st.text_input(
            t["phone"], value=profile.get("phone") or ""
        )
        location = st.text_input(
            t["location"], value=profile.get("location") or ""
        )
        headline = st.text_input(
            t["headline"], value=profile.get("headline") or ""
        )
        bio = st.text_area(
            t["bio"], value=profile.get("bio") or ""
        )
        save_profile = st.form_submit_button(t["save"])

    if save_profile:
        try:
            supabase.table("profiles").update({
                "full_name": full_name,
                "phone": phone or None,
                "location": location or None,
                "headline": headline or None,
                "bio": bio or None
            }).eq("id", user.id).execute()
            st.success(t["success"])
            st.rerun()
        except Exception as e:
            db_error(e)

# -------------------- POST JOB --------------------

elif page == t["post"]:
    st.title(t["post"])

    if not company_data:
        st.warning(t["no_company"])
    else:
        with st.form("job_form"):
            title = st.text_input(t["title"])
            description = st.text_area(t["description"], height=160)
            location = st.text_input(t["location"])
            employment_type = st.selectbox(
                t["type"],
                [t["fulltime"], t["parttime"], t["internship"]]
            )
            workplace_type = st.selectbox(
                t["workplace"],
                [t["remote"], t["onsite"], t["hybrid"]]
            )
            experience_level = st.selectbox(
                t["experience"],
                [t["entry"], t["mid"], t["senior"]]
            )
            publish_job = st.form_submit_button(t["publish"])

        if publish_job:
            if not title or not description:
                st.warning(t["empty"])
            else:
                type_map = {
                    t["fulltime"]: "Full-time",
                    t["parttime"]: "Part-time",
                    t["internship"]: "Internship"
                }
                workplace_map = {
                    t["remote"]: "Remote",
                    t["onsite"]: "On-site",
                    t["hybrid"]: "Hybrid"
                }
                experience_map = {
                    t["entry"]: "Entry",
                    t["mid"]: "Mid",
                    t["senior"]: "Senior"
                }
                try:
                    supabase.table("jobs").insert({
                        "company_id": company_data["id"],
                        "title": title,
                        "description": description,
                        "location": location or None,
                        "employment_type": type_map[employment_type],
                        "workplace_type": workplace_map[workplace_type],
                        "experience_level": experience_map[experience_level],
                        "status": "published"
                    }).execute()
                    st.success(t["success"])
                except Exception as e:
                    db_error(e)

# -------------------- MANAGE JOBS --------------------

elif page == t["manage"]:
    st.title(t["manage"])
    if not company_data:
        st.warning(t["no_company"])
    else:
        try:
            jobs_data = (
                supabase.table("jobs")
                .select("*")
                .eq("company_id", company_data["id"])
                .order("created_at", desc=True)
                .execute().data or []
            )
            for job in jobs_data:
                with st.container(border=True):
                    st.subheader(job["title"])
                    st.caption(job.get("status", ""))
                    if st.button("🗑️ " + ("حذف الوظيفة" if st.session_state.lang == "ar" else "Delete Job"), key=f'del_{job["id"]}'):
                        supabase.table("jobs").delete().eq(
                            "id", job["id"]
                        ).execute()
                        st.rerun()
        except Exception as e:
            db_error(e)

# -------------------- APPLICANTS --------------------

elif page == t["applicants"]:
    st.title(t["applicants"])
    if not company_data:
        st.warning(t["no_company"])
    else:
        try:
            jobs_data = (
                supabase.table("jobs")
                .select("id, title")
                .eq("company_id", company_data["id"])
                .execute().data or []
            )
            job_ids = [j["id"] for j in jobs_data]
            if job_ids:
                apps = (
                    supabase.table("applications")
                    .select("*")
                    .in_("job_id", job_ids)
                    .order("created_at", desc=True)
                    .execute().data or []
                )
                job_names = {j["id"]: j["title"] for j in jobs_data}
                for app in apps:
                    with st.container(border=True):
                        st.subheader(job_names.get(app["job_id"], "Job"))
                        st.write(f'Applicant ID: {app["applicant_id"]}')
                        st.caption(
                            f'{t["status"]}: {app.get("status", "")}'
                        )
            else:
                st.info(t["no_applications"])
        except Exception as e:
            db_error(e)

st.divider()
st.caption("🌉 CareerBridge AI | Connecting Talent With Opportunity")
