
import streamlit as st
import pandas as pd
import re
from io import BytesIO
from pypdf import PdfReader
from supabase import create_client
from datetime import datetime

# =========================
# APP CONFIG
# =========================
st.set_page_config(
    page_title="CareerBridge AI",
    page_icon="💼",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background-color:#f5f7fb;}
.main-title {
    background:linear-gradient(120deg,#102a43,#176b87);
    color:white;
    padding:25px;
    border-radius:15px;
    text-align:center;
    margin-bottom:20px;
}
.card {
    background:white;
    padding:18px;
    border-radius:12px;
    border:1px solid #e5eaf0;
    margin-bottom:12px;
}
.small {color:#64748b;font-size:13px;}
</style>
""", unsafe_allow_html=True)

# =========================
# LANGUAGE
# =========================
if "language" not in st.session_state:
    st.session_state.language = "العربية"

language = st.sidebar.selectbox(
    "Language / اللغة",
    ["العربية", "English"],
    index=0 if st.session_state.language == "العربية" else 1
)
st.session_state.language = language
AR = language == "العربية"

T = {
    "title": "جسر المسار المهني" if AR else "CareerBridge AI",
    "subtitle": "منصتك الذكية للربط بين الخريجين وفرص العمل" if AR
                else "Your smart bridge between graduates and jobs",
    "login": "تسجيل الدخول" if AR else "Login",
    "signup": "إنشاء حساب" if AR else "Create Account",
    "email": "البريد الإلكتروني" if AR else "Email",
    "password": "كلمة المرور" if AR else "Password",
    "name": "الاسم الكامل" if AR else "Full Name",
    "role": "نوع الحساب" if AR else "Account Type",
    "seeker": "باحث عن عمل" if AR else "Job Seeker",
    "company": "شركة / صاحب عمل" if AR else "Company / Employer",
    "logout": "تسجيل الخروج" if AR else "Logout",
    "dashboard": "الرئيسية" if AR else "Dashboard",
    "jobs": "استكشاف الوظائف" if AR else "Explore Jobs",
    "applications": "طلباتي" if AR else "My Applications",
    "profile": "الملف الشخصي" if AR else "My Profile",
    "resume": "تحليل السيرة الذاتية" if AR else "Resume Analysis",
    "post_job": "نشر وظيفة" if AR else "Post a Job",
    "manage_jobs": "إدارة الوظائف" if AR else "Manage Jobs",
    "welcome": "مرحبًا بك في CareerBridge AI" if AR
               else "Welcome to CareerBridge AI",
    "save": "حفظ" if AR else "Save",
    "search": "بحث" if AR else "Search",
    "no_jobs": "لا توجد وظائف منشورة حاليًا." if AR
               else "No jobs published yet.",
    "success": "تمت العملية بنجاح." if AR else "Operation completed.",
    "error": "حدث خطأ. حاول مرة أخرى." if AR else "An error occurred. Please try again."
}

# =========================
# SUPABASE CONNECTION
# =========================
@st.cache_resource
def get_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

try:
    supabase = get_supabase()
except Exception:
    st.error(
        "تعذر الاتصال بقاعدة البيانات. تحقق من إعدادات Secrets في Streamlit."
        if AR else
        "Database connection failed. Check Streamlit Secrets."
    )
    st.stop()

# =========================
# SESSION
# =========================
if "user" not in st.session_state:
    st.session_state.user = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

def set_user_session(response):
    session = getattr(response, "session", None)
    user = getattr(response, "user", None)

    if session and user:
        st.session_state.user = user
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token
        try:
            supabase.auth.set_session(
                session.access_token,
                session.refresh_token
            )
        except Exception:
            pass
        return True

    return False

def restore_session():
    if st.session_state.access_token and st.session_state.refresh_token:
        try:
            supabase.auth.set_session(
                st.session_state.access_token,
                st.session_state.refresh_token
            )
            return True
        except Exception:
            st.session_state.user = None
            st.session_state.access_token = None
            st.session_state.refresh_token = None
    return False

def current_user():
    return st.session_state.user

# =========================
# AUTHENTICATION
# =========================
def auth_page():
    st.markdown(
        f'<div class="main-title"><h1>{T["title"]}</h1>'
        f'<p>{T["subtitle"]}</p></div>',
        unsafe_allow_html=True
    )

    login_tab, signup_tab = st.tabs([T["login"], T["signup"]])

    with login_tab:
        st.subheader(T["login"])
        email = st.text_input(T["email"], key="login_email")
        password = st.text_input(
            T["password"], type="password", key="login_password"
        )

        if st.button(T["login"], use_container_width=True):
            if not email.strip() or not password:
                st.warning(
                    "أدخل البريد وكلمة المرور."
                    if AR else "Enter your email and password."
                )
            else:
                try:
                    response = supabase.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": password
                    })

                    if set_user_session(response):
                        st.success(
                            "تم تسجيل الدخول."
                            if AR else "Login successful."
                        )
                        st.rerun()
                    else:
                        st.error(
                            "لم يتم إنشاء جلسة. تحقق من بيانات الدخول."
                            if AR else "Login session was not created."
                        )

                except Exception as e:
                    st.error(
                        "تعذر تسجيل الدخول. تحقق من البريد وكلمة المرور."
                        if AR else
                        "Login failed. Check your email and password."
                    )
                    st.caption(str(e))

    with signup_tab:
        st.subheader(T["signup"])

        full_name = st.text_input(T["name"], key="signup_name")
        email = st.text_input(T["email"], key="signup_email")
        password = st.text_input(
            T["password"],
            type="password",
            key="signup_password"
        )

        # قيم داخلية إنجليزية ثابتة، والواجهة تعرض النص المترجم فقط
        role_value = st.selectbox(
            T["role"],
            ["job_seeker", "employer"],
            format_func=lambda x: (
                T["seeker"] if x == "job_seeker" else T["company"]
            )
        )

        if st.button(T["signup"], use_container_width=True):
            if not full_name.strip() or not email.strip() or not password:
                st.warning(
                    "أكمل جميع الحقول."
                    if AR else "Please complete all fields."
                )

            elif len(password) < 6:
                st.warning(
                    "كلمة المرور يجب ألا تقل عن 6 أحرف."
                    if AR else "Password must be at least 6 characters."
                )

            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                st.warning(
                    "البريد الإلكتروني غير صحيح."
                    if AR else "Invalid email address."
                )

            else:
                try:
                    # لا نرسل النص العربي إلى بيانات الحساب
                    database_role = (
                        "Job Seeker"
                        if role_value == "job_seeker"
                        else "Company"
                    )

                    response = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password,
                        "options": {
                            "data": {
                                "role": database_role
                            }
                        }
                    })

                    if set_user_session(response):
                        # حفظ الاسم بعد إنشاء الجلسة
                        try:
                            supabase.table("profiles").upsert({
                                "id": str(st.session_state.user.id),
                                "full_name": full_name.strip(),
                                "role": database_role
                            }).execute()
                        except Exception:
                            pass

                        st.success(
                            "تم إنشاء الحساب بنجاح."
                            if AR else "Account created successfully."
                        )
                        st.rerun()

                    else:
                        st.success(
                            "تم إرسال طلب التسجيل. إذا طُلب منك تأكيد البريد، افتح بريدك الإلكتروني ثم ارجع وسجّل الدخول."
                            if AR else
                            "Signup submitted. If email confirmation is required, confirm your email and then log in."
                        )

                except UnicodeEncodeError:
                    st.error(
                        "حدث خطأ في ترميز البيانات. تأكد أن البريد وكلمة المرور لا يحتويان على أحرف غير معتادة، ثم أعد المحاولة."
                        if AR else
                        "Text encoding error. Check your email and password, then try again."
                    )

                except Exception as e:
                    error_text = str(e)
                    if "already registered" in error_text.lower() or "user already registered" in error_text.lower():
                        st.error(
                            "هذا البريد مسجل مسبقًا. انتقل إلى تسجيل الدخول."
                            if AR else "This email is already registered. Please log in."
                        )
                    else:
                        st.error(
                            "تعذر إنشاء الحساب. راجع البيانات وحاول مجددًا."
                            if AR else "Signup failed. Check your details and try again."
                        )
                        st.caption(error_text[:500])

# =========================
# DATABASE HELPERS
# =========================
def get_profile(user_id):
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", str(user_id))
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None

def get_user_role():
    user = current_user()
    if not user:
        return None
    try:
        profile = get_profile(user.id)
        if profile:
            return profile.get("role")
    except Exception:
        pass
    return None

def get_company(user_id):
    result = (
        supabase.table("companies")
        .select("*")
        .eq("owner_id", str(user_id))
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None

# =========================
# MAIN PAGES
# =========================
def dashboard():
    st.markdown(
        f'<div class="main-title"><h1>{T["welcome"]}</h1>'
        f'<p>{T["subtitle"]}</p></div>',
        unsafe_allow_html=True
    )

    st.write(
        "منصة تساعد الخريجين على اكتشاف الفرص المناسبة، "
        "وتساعد الشركات على الوصول إلى الكفاءات."
        if AR else
        "A platform helping graduates discover suitable opportunities "
        "and companies find talent."
    )

    col1, col2, col3 = st.columns(3)

    try:
        jobs = supabase.table("jobs").select("id").eq(
            "status", "published"
        ).execute().data
        job_count = len(jobs)
    except Exception:
        job_count = 0

    try:
        apps = supabase.table("applications").select("id").eq(
            "applicant_id", str(current_user().id)
        ).execute().data
        app_count = len(apps)
    except Exception:
        app_count = 0

    col1.metric("الوظائف المتاحة" if AR else "Available Jobs", job_count)
    col2.metric("طلباتي" if AR else "My Applications", app_count)
    col3.metric("حالة الحساب" if AR else "Account", "نشط" if AR else "Active")

def explore_jobs():
    st.header(T["jobs"])
    search = st.text_input(
        "ابحث عن مسمى وظيفي أو موقع" if AR
        else "Search job title or location"
    )

    try:
        result = (
            supabase.table("jobs")
            .select("*")
            .eq("status", "published")
            .order("created_at", desc=True)
            .execute()
        )
        jobs = result.data or []

        if search.strip():
            term = search.strip().lower()
            jobs = [
                job for job in jobs
                if term in str(job.get("title", "")).lower()
                or term in str(job.get("location", "")).lower()
            ]

        if not jobs:
            st.info(T["no_jobs"])

        for job in jobs:
            with st.container(border=True):
                st.subheader(job.get("title", ""))
                st.write(job.get("description", ""))
                st.caption(
                    f'{job.get("location") or "—"} | '
                    f'{job.get("employment_type") or "—"} | '
                    f'{job.get("experience_level") or "—"}'
                )

                salary_min = job.get("salary_min")
                salary_max = job.get("salary_max")
                if salary_min or salary_max:
                    st.write(
                        f'{salary_min or ""} - {salary_max or ""} '
                        f'{job.get("currency") or ""}'
                    )

                if st.button(
                    "التقديم على الوظيفة" if AR else "Apply",
                    key=f'apply_{job["id"]}'
                ):
                    try:
                        supabase.table("applications").insert({
                            "job_id": job["id"],
                            "applicant_id": str(current_user().id),
                            "status": "pending"
                        }).execute()

                        st.success(
                            "تم إرسال طلبك."
                            if AR else "Application submitted."
                        )
                    except Exception as e:
                        st.error(
                            "تعذر التقديم. ربما سبق أن قدمت على هذه الوظيفة."
                            if AR else
                            "Application failed. You may have already applied."
                        )
                        st.caption(str(e)[:300])

    except Exception as e:
        st.error(T["error"])
        st.caption(str(e)[:300])

def my_applications():
    st.header(T["applications"])
    try:
        result = (
            supabase.table("applications")
            .select("id,job_id,status,created_at")
            .eq("applicant_id", str(current_user().id))
            .order("created_at", desc=True)
            .execute()
        )

        applications = result.data or []
        if not applications:
            st.info(
                "لم تقدم على أي وظيفة بعد."
                if AR else "You have not applied to any jobs yet."
            )
            return

        for app in applications:
            with st.container(border=True):
                st.write(f'**{app["status"]}**')
                st.caption(
                    f'Job ID: {app["job_id"]} | {app.get("created_at") or ""}'
                )
    except Exception as e:
        st.error(T["error"])
        st.caption(str(e)[:300])

def profile_page():
    st.header(T["profile"])
    user = current_user()

    try:
        profile = get_profile(user.id) or {}
    except Exception:
        profile = {}

    name = st.text_input(
        T["name"],
        value=profile.get("full_name") or ""
    )
    phone = st.text_input(
        "رقم الهاتف" if AR else "Phone",
        value=profile.get("phone") or ""
    )
    location = st.text_input(
        "الموقع" if AR else "Location",
        value=profile.get("location") or ""
    )
    headline = st.text_input(
        "التخصص أو العنوان المهني" if AR else "Professional headline",
        value=profile.get("headline") or ""
    )
    bio = st.text_area(
        "نبذة عنك" if AR else "About you",
        value=profile.get("bio") or ""
    )

    if st.button(T["save"]):
        try:
            supabase.table("profiles").upsert({
                "id": str(user.id),
                "full_name": name,
                "phone": phone,
                "location": location,
                "headline": headline,
                "bio": bio
            }).execute()
            st.success(T["success"])
        except Exception as e:
            st.error(T["error"])
            st.caption(str(e)[:300])

def resume_analysis():
    st.header(T["resume"])
    st.write(
        "ارفع ملف PDF لاستخراج النص وتحليل الكلمات والمهارات الظاهرة فيه."
        if AR else
        "Upload a PDF to extract its text and identify skills and keywords."
    )

    uploaded = st.file_uploader(
        "اختر ملف PDF" if AR else "Choose PDF file",
        type=["pdf"]
    )

    if uploaded:
        try:
            reader = PdfReader(BytesIO(uploaded.getvalue()))
            extracted = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )

            st.subheader("النص المستخرج" if AR else "Extracted Text")
            st.text_area(
                "محتوى السيرة الذاتية" if AR else "Resume content",
                extracted,
                height=220
            )

            skills = [
                "python", "java", "php", "sql", "html", "css",
                "javascript", "networking", "linux", "excel",
                "communication", "programming", "cybersecurity"
            ]

            found = [
                skill for skill in skills
                if skill in extracted.lower()
            ]

            st.subheader(
                "المهارات المكتشفة" if AR else "Detected Skills"
            )
            if found:
                st.write(", ".join(found))
            else:
                st.info(
                    "لم يتم اكتشاف مهارات من القائمة الأساسية."
                    if AR else "No skills from the basic list were detected."
                )

            st.caption(
                "هذا تحليل أولي للكلمات وليس تقييمًا نهائيًا للسيرة الذاتية."
                if AR else
                "This is a basic keyword scan, not a full AI resume evaluation."
            )

        except Exception as e:
            st.error(
                "تعذر قراءة الملف. تأكد أنه PDF صالح."
                if AR else "Could not read the PDF file."
            )
            st.caption(str(e)[:300])

def create_company():
    user = current_user()
    st.subheader(
        "بيانات الشركة" if AR else "Company Profile"
    )

    try:
        existing = get_company(user.id)
    except Exception:
        existing = None

    if existing:
        st.success(
            f'الشركة المسجلة: {existing.get("name")}'
            if AR else f'Registered company: {existing.get("name")}'
        )
        return existing

    name = st.text_input("اسم الشركة" if AR else "Company Name")
    industry = st.text_input("المجال" if AR else "Industry")
    location = st.text_input("الموقع" if AR else "Location")
    website = st.text_input("الموقع الإلكتروني" if AR else "Website")
    description = st.text_area("وصف الشركة" if AR else "Description")

    if st.button("حفظ بيانات الشركة" if AR else "Save Company"):
        if not name.strip():
            st.warning(
                "أدخل اسم الشركة."
                if AR else "Enter the company name."
            )
        else:
            try:
                supabase.table("companies").insert({
                    "owner_id": str(user.id),
                    "name": name.strip(),
                    "industry": industry,
                    "location": location,
                    "website": website,
                    "description": description,
                    "verification_status": "pending"
                }).execute()
                st.success(T["success"])
                st.rerun()
            except Exception as e:
                st.error(T["error"])
                st.caption(str(e)[:300])

def post_job():
    st.header(T["post_job"])
    user = current_user()

    try:
        company = get_company(user.id)
    except Exception:
        company = None

    if not company:
        st.info(
            "أنشئ ملف الشركة أولًا من قسم نشر وظيفة."
            if AR else "Create your company profile first."
        )
        create_company()
        return

    title = st.text_input("المسمى الوظيفي" if AR else "Job Title")
    description = st.text_area("وصف الوظيفة" if AR else "Job Description")
    location = st.text_input("الموقع" if AR else "Location")

    employment = st.selectbox(
        "نوع الوظيفة" if AR else "Employment Type",
        ["Full-time", "Part-time", "Internship", "Remote"]
    )

    experience = st.selectbox(
        "مستوى الخبرة" if AR else "Experience Level",
        ["Entry", "Junior", "Mid", "Senior"]
    )

    salary_min = st.number_input(
        "الحد الأدنى للراتب" if AR else "Minimum Salary",
        min_value=0
    )
    salary_max = st.number_input(
        "الحد الأعلى للراتب" if AR else "Maximum Salary",
        min_value=0
    )

    if st.button("نشر الوظيفة" if AR else "Publish Job"):
        if not title.strip() or not description.strip():
            st.warning(
                "أدخل المسمى والوصف."
                if AR else "Enter a title and description."
            )
        else:
            try:
                supabase.table("jobs").insert({
                    "company_id": company["id"],
                    "title": title.strip(),
                    "description": description.strip(),
                    "location": location,
                    "employment_type": employment,
                    "workplace_type": "onsite",
                    "experience_level": experience,
                    "salary_min": salary_min or None,
                    "salary_max": salary_max or None,
                    "currency": "YER",
                    "status": "published",
                    "published_at": datetime.utcnow().isoformat()
                }).execute()

                st.success(T["success"])
                st.rerun()
            except Exception as e:
                st.error(T["error"])
                st.caption(str(e)[:300])

def manage_jobs():
    st.header(T["manage_jobs"])
    user = current_user()

    try:
        company = get_company(user.id)
        if not company:
            st.info(
                "أنشئ ملف الشركة أولًا."
                if AR else "Create your company profile first."
            )
            return

        result = (
            supabase.table("jobs")
            .select("*")
            .eq("company_id", company["id"])
            .order("created_at", desc=True)
            .execute()
        )

        jobs = result.data or []
        if not jobs:
            st.info(
                "لم تنشر وظائف بعد."
                if AR else "You have not posted any jobs yet."
            )

        for job in jobs:
            with st.container(border=True):
                st.subheader(job.get("title", ""))
                st.write(job.get("description", ""))
                st.caption(job.get("status", ""))

                if st.button(
                    "حذف الوظيفة" if AR else "Delete Job",
                    key=f'delete_{job["id"]}'
                ):
                    supabase.table("jobs").delete().eq(
                        "id", job["id"]
                    ).execute()
                    st.success(T["success"])
                    st.rerun()

    except Exception as e:
        st.error(T["error"])
        st.caption(str(e)[:300])

# =========================
# APP ROUTING
# =========================
if not st.session_state.user:
    restore_session()

if not st.session_state.user:
    auth_page()
    st.stop()

user = current_user()
role = get_user_role()

st.sidebar.markdown(f"### {T['title']}")
st.sidebar.write(
    user.email if getattr(user, "email", None) else ""
)

if role == "Company":
    pages = [
        T["dashboard"],
        T["post_job"],
        T["manage_jobs"],
        T["profile"]
    ]
else:
    pages = [
        T["dashboard"],
        T["jobs"],
        T["applications"],
        T["resume"],
        T["profile"]
    ]

page = st.sidebar.radio(
    "القائمة" if AR else "Menu",
    pages
)

if st.sidebar.button(T["logout"], use_container_width=True):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "user", "access_token", "refresh_token"
    ]:
        st.session_state[key] = None

    st.rerun()

if page == T["dashboard"]:
    dashboard()
elif page == T["jobs"]:
    explore_jobs()
elif page == T["applications"]:
    my_applications()
elif page == T["profile"]:
    profile_page()
elif page == T["resume"]:
    resume_analysis()
elif page == T["post_job"]:
    post_job()
elif page == T["manage_jobs"]:
    manage_jobs()

st.sidebar.markdown("---")
st.sidebar.caption("CareerBridge AI © 2026")
