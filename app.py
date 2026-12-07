
import streamlit as st
from supabase import create_client
from datetime import datetime, timezone
import re

st.set_page_config(
    page_title="CareerBridge AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {direction: rtl; text-align: right;}
[data-testid="stSidebar"] {direction: rtl; text-align: right;}
h1,h2,h3,p,label {text-align: right;}
div.stButton > button {
    width: 100%;
    border-radius: 10px;
    font-weight: bold;
}
.hero {
    padding: 24px;
    border-radius: 16px;
    background: linear-gradient(120deg,#102b46,#176b87);
    color: white;
    text-align: center;
    margin-bottom: 20px;
}
.small-note {color: #777; font-size: 13px;}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# 1. إعداد الاتصال
# -----------------------------

@st.cache_resource
def get_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_ANON_KEY"]
    return create_client(url, key)


try:
    supabase = get_supabase()
except Exception as e:
    st.error("تعذر الاتصال بقاعدة البيانات. تحقق من إعدادات Secrets في Streamlit.")
    st.stop()


if "user" not in st.session_state:
    st.session_state.user = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None


def set_auth_session(response):
    session = getattr(response, "session", None)
    user = getattr(response, "user", None)

    if session and user:
        st.session_state.user = user
        st.session_state.access_token = session.access_token
        supabase.auth.set_session(
            session.access_token,
            session.refresh_token
        )
        return True
    return False


def current_user_id():
    user = st.session_state.user
    if not user:
        return None
    return user.id


def get_profile():
    uid = current_user_id()
    if not uid:
        return None

    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", uid)
        .maybe_single()
        .execute()
    )
    return result.data


def save_profile(full_name, role, phone="", location="", headline="", bio=""):
    uid = current_user_id()
    data = {
        "id": uid,
        "full_name": full_name,
        "role": role,
        "phone": phone,
        "location": location,
        "headline": headline,
        "bio": bio,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    return supabase.table("profiles").upsert(data).execute()


def safe_text(value):
    return str(value or "").strip()


# -----------------------------
# 2. واجهة البداية
# -----------------------------

st.markdown("""
<div class="hero">
<h1>CareerBridge AI 🎓</h1>
<h3>جسر يربط المواهب بالفرص الوظيفية</h3>
<p>منصة ذكية لمساعدة الخريجين والشركات على الوصول إلى التوافق المهني</p>
</div>
""", unsafe_allow_html=True)


# -----------------------------
# 3. تسجيل الدخول والتسجيل
# -----------------------------

if not st.session_state.user:

    st.sidebar.title("مرحباً بك")
    page = st.sidebar.radio(
        "القائمة",
        ["تسجيل الدخول", "إنشاء حساب", "استعراض الوظائف"]
    )

    if page == "تسجيل الدخول":
        st.subheader("تسجيل الدخول")

        with st.form("login_form"):
            email = st.text_input("البريد الإلكتروني")
            password = st.text_input("كلمة المرور", type="password")
            submitted = st.form_submit_button("دخول")

        if submitted:
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })
                if set_auth_session(response):
                    st.success("تم تسجيل الدخول بنجاح")
                    st.rerun()
                else:
                    st.error("تعذر إنشاء جلسة الدخول.")
            except Exception as e:
                st.error(f"فشل تسجيل الدخول: {e}")

    elif page == "إنشاء حساب":
        st.subheader("إنشاء حساب جديد")

        with st.form("signup_form"):
            full_name = st.text_input("الاسم الكامل")
            email = st.text_input("البريد الإلكتروني")
            password = st.text_input("كلمة المرور", type="password")
            role_label = st.selectbox(
                "نوع الحساب",
                ["باحث عن عمل", "شركة / صاحب عمل"]
            )
            submitted = st.form_submit_button("إنشاء الحساب")

        if submitted:
            if not full_name.strip() or not email.strip() or len(password) < 6:
                st.warning("أدخل الاسم والبريد وكلمة مرور من 6 أحرف على الأقل.")
            else:
                role = "employer" if role_label == "شركة / صاحب عمل" else "job_seeker"

                try:
                    response = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password,
                        "options": {
                            "data": {
                                "full_name": full_name.strip(),
                                "role": role
                            }
                        }
                    })

                    if set_auth_session(response):
                        st.success("تم إنشاء الحساب وتسجيل الدخول.")
                        st.rerun()
                    else:
                        st.success(
                            "تم إرسال طلب التسجيل. تحقق من بريدك الإلكتروني "
                            "لتأكيد الحساب، ثم سجل الدخول."
                        )
                except Exception as e:
                    st.error(f"تعذر إنشاء الحساب: {e}")

    elif page == "استعراض الوظائف":
        st.subheader("الوظائف المنشورة")
        try:
            jobs = (
                supabase.table("jobs")
                .select("*")
                .eq("status", "published")
                .order("created_at", desc=True)
                .execute()
            ).data or []

            if not jobs:
                st.info("لا توجد وظائف منشورة حالياً.")
            for job in jobs:
                with st.container(border=True):
                    st.subheader(job.get("title", "وظيفة"))
                    st.write(job.get("description", ""))
                    st.caption(
                        f"الموقع: {job.get('location') or 'غير محدد'} | "
                        f"الخبرة: {job.get('experience_level') or 'غير محددة'}"
                    )
        except Exception as e:
            st.error(f"تعذر تحميل الوظائف: {e}")

    st.stop()


# -----------------------------
# 4. بيانات المستخدم
# -----------------------------

try:
    profile = get_profile()
except Exception as e:
    st.error(f"تعذر تحميل الملف الشخصي: {e}")
    st.stop()

if not profile:
    st.warning("لم يتم العثور على ملفك الشخصي.")
    st.info("يمكنك تسجيل الخروج ثم إنشاء الحساب مجدداً، أو مراجعة إعدادات قاعدة البيانات.")
    if st.button("تسجيل الخروج"):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.rerun()
    st.stop()


role = profile.get("role", "job_seeker")
is_employer = role == "employer"
uid = current_user_id()


# -----------------------------
# 5. القائمة الجانبية
# -----------------------------

st.sidebar.title("CareerBridge AI")
st.sidebar.write(f"مرحباً، {profile.get('full_name') or 'مستخدم'}")

if is_employer:
    pages = [
        "لوحة التحكم",
        "ملف الشركة",
        "نشر وظيفة",
        "إدارة الوظائف",
        "طلبات التقديم"
    ]
else:
    pages = [
        "لوحة التحكم",
        "ملفي الشخصي",
        "الوظائف",
        "مهاراتي والمطابقة",
        "طلباتي"
    ]

selected_page = st.sidebar.radio("التنقل", pages)

if st.sidebar.button("تسجيل الخروج"):
    supabase.auth.sign_out()
    st.session_state.user = None
    st.session_state.access_token = None
    st.rerun()


# -----------------------------
# 6. لوحة التحكم
# -----------------------------

if selected_page == "لوحة التحكم":
    st.title("لوحة التحكم")

    if is_employer:
        st.success("أهلاً بك في مساحة أصحاب العمل.")

        company = (
            supabase.table("companies")
            .select("*")
            .eq("owner_id", uid)
            .limit(1)
            .execute()
        ).data or []

        jobs = (
            supabase.table("jobs")
            .select("id", count="exact")
            .eq("company_id", company[0]["id"])
            .execute()
        ).count if company else 0

        applications = 0
        if company:
            job_ids = [j["id"] for j in (
                supabase.table("jobs")
                .select("id")
                .eq("company_id", company[0]["id"])
                .execute()
            ).data or []]

            if job_ids:
                applications = (
                    supabase.table("applications")
                    .select("id", count="exact")
                    .in_("job_id", job_ids)
                    .execute()
                ).count or 0

        c1, c2 = st.columns(2)
        c1.metric("الوظائف", jobs or 0)
        c2.metric("طلبات التقديم", applications)

    else:
        st.success("أهلاً بك في CareerBridge AI.")
        applications = (
            supabase.table("applications")
            .select("id", count="exact")
            .eq("applicant_id", uid)
            .execute()
        ).count or 0

        c1, c2 = st.columns(2)
        c1.metric("طلبات التقديم", applications)
        c2.metric("حالة الحساب", "باحث عن عمل")

    st.info("استخدم القائمة الجانبية للوصول إلى خدمات المنصة.")


# -----------------------------
# 7. الملف الشخصي للباحث
# -----------------------------

elif selected_page == "ملفي الشخصي":
    st.title("ملفي الشخصي")

    with st.form("profile_form"):
        name = st.text_input("الاسم الكامل", profile.get("full_name") or "")
        phone = st.text_input("رقم الهاتف", profile.get("phone") or "")
        location = st.text_input("الموقع", profile.get("location") or "")
        headline = st.text_input("المسمى المهني", profile.get("headline") or "")
        bio = st.text_area("نبذة عنك", profile.get("bio") or "")
        save = st.form_submit_button("حفظ التعديلات")

    if save:
        try:
            save_profile(name, "job_seeker", phone, location, headline, bio)
            st.success("تم حفظ الملف الشخصي.")
            st.rerun()
        except Exception as e:
            st.error(f"تعذر الحفظ: {e}")


# -----------------------------
# 8. ملف الشركة
# -----------------------------

elif selected_page == "ملف الشركة":
    st.title("ملف الشركة")

    existing = (
        supabase.table("companies")
        .select("*")
        .eq("owner_id", uid)
        .limit(1)
        .execute()
    ).data or []

    company = existing[0] if existing else {}

    with st.form("company_form"):
        name = st.text_input("اسم الشركة", company.get("name", ""))
        website = st.text_input("الموقع الإلكتروني", company.get("website", ""))
        industry = st.text_input("المجال", company.get("industry", ""))
        location = st.text_input("الموقع", company.get("location", ""))
        description = st.text_area("وصف الشركة", company.get("description", ""))
        save = st.form_submit_button("حفظ الشركة")

    if save:
        if not name.strip():
            st.warning("اسم الشركة مطلوب.")
        else:
            try:
                data = {
                    "owner_id": uid,
                    "name": name,
                    "website": website,
                    "industry": industry,
                    "location": location,
                    "description": description
                }
                if company.get("id"):
                    supabase.table("companies").update(data).eq(
                        "id", company["id"]
                    ).execute()
                else:
                    supabase.table("companies").insert(data).execute()

                st.success("تم حفظ بيانات الشركة.")
                st.rerun()
            except Exception as e:
                st.error(f"تعذر حفظ الشركة: {e}")


# -----------------------------
# 9. نشر وظيفة
# -----------------------------

elif selected_page == "نشر وظيفة":
    st.title("نشر فرصة وظيفية")

    company = (
        supabase.table("companies")
        .select("*")
        .eq("owner_id", uid)
        .limit(1)
        .execute()
    ).data or []

    if not company:
        st.warning("أكمل ملف الشركة أولاً.")
    else:
        with st.form("job_form"):
            title = st.text_input("عنوان الوظيفة")
            description = st.text_area("وصف الوظيفة")

            employment_options = {
                "دوام كامل": "full_time",
                "دوام جزئي": "part_time",
                "تدريب": "internship",
                "عمل حر": "freelance"
            }

            employment_label = st.selectbox(
                "نوع العمل",
                list(employment_options.keys())
            )
            employment = employment_options[employment_label]

            workplace_options = {
                "حضوري": "onsite",
                "عن بعد": "remote",
                "هجين": "hybrid"
            }

            workplace_label = st.selectbox(
                "مكان العمل",
                list(workplace_options.keys())
            )
            workplace = workplace_options[workplace_label]

            location = st.text_input("الموقع")

            experience_options = {
                "مبتدئ": "entry",
                "متوسط": "mid",
                "متقدم": "senior"
            }

            experience_label = st.selectbox(
                "مستوى الخبرة",
                list(experience_options.keys())
            )
            experience = experience_options[experience_label]

            salary_min = st.number_input(
                "الحد الأدنى للراتب",
                min_value=0
            )
            salary_max = st.number_input(
                "الحد الأعلى للراتب",
                min_value=0
            )
            currency = st.selectbox("العملة", ["YER", "USD"])

            publish = st.form_submit_button("نشر الوظيفة")

        if publish:
            if not title.strip() or not description.strip():
                st.warning("العنوان والوصف مطلوبان.")
            elif salary_max and salary_max < salary_min:
                st.warning("الراتب الأعلى لا يمكن أن يكون أقل من الأدنى.")
            else:
                try:
                    supabase.table("jobs").insert({
                        "company_id": company[0]["id"],
                        "title": title.strip(),
                        "description": description.strip(),
                        "employment_type": employment,
                        "workplace_type": workplace,
                        "location": location.strip(),
                        "experience_level": experience,
                        "salary_min": salary_min or None,
                        "salary_max": salary_max or None,
                        "currency": currency,
                        "status": "published",
                        "published_at": datetime.now(
                            timezone.utc
                        ).isoformat()
                    }).execute()

                    st.success("تم نشر الوظيفة بنجاح.")
                    st.rerun()

                except Exception as e:
                    st.error(f"تعذر نشر الوظيفة: {e}")

# -----------------------------
# 10. إدارة وظائف الشركة
# -----------------------------

elif selected_page == "إدارة الوظائف":
    st.title("إدارة الوظائف")

    company = (
        supabase.table("companies")
        .select("id")
        .eq("owner_id", uid)
        .limit(1)
        .execute()
    ).data or []

    if not company:
        st.info("أنشئ ملف الشركة أولاً.")
    else:
        jobs = (
            supabase.table("jobs")
            .select("*")
            .eq("company_id", company[0]["id"])
            .order("created_at", desc=True)
            .execute()
        ).data or []

        for job in jobs:
            with st.container(border=True):
                st.subheader(job["title"])
                st.write(job.get("description", ""))
                st.caption("الحالة: " + str(job.get("status", "")))

                new_status = st.selectbox(
                    "حالة الوظيفة",
                    ["published", "closed", "draft"],
                    index=["published", "closed", "draft"].index(
                        job.get("status", "published")
                    ) if job.get("status") in ["published", "closed", "draft"] else 0,
                    key=f"status_{job['id']}"
                )

                if st.button("تحديث الحالة", key=f"update_{job['id']}"):
                    try:
                        supabase.table("jobs").update({
                            "status": new_status
                        }).eq("id", job["id"]).eq(
                            "company_id", company[0]["id"]
                        ).execute()
                        st.success("تم تحديث الوظيفة.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"تعذر التحديث: {e}")


# -----------------------------
# 11. عرض الوظائف والتقديم
# -----------------------------

elif selected_page == "الوظائف":
    st.title("استكشف الوظائف")

    search = st.text_input("ابحث بعنوان الوظيفة أو الموقع")

    try:
        query = (
            supabase.table("jobs")
            .select("*")
            .eq("status", "published")
            .order("created_at", desc=True)
        )
        jobs = query.execute().data or []

        if search.strip():
            term = search.strip().lower()
            jobs = [
                j for j in jobs
                if term in safe_text(j.get("title")).lower()
                or term in safe_text(j.get("location")).lower()
                or term in safe_text(j.get("description")).lower()
            ]

        for job in jobs:
            with st.container(border=True):
                st.subheader(job.get("title", "وظيفة"))
                st.write(job.get("description", ""))
                st.caption(
                    f"{job.get('location') or 'غير محدد'} | "
                    f"{job.get('employment_type') or ''} | "
                    f"{job.get('experience_level') or ''}"
                )

                with st.expander("تفاصيل والتقديم"):
                    cover = st.text_area(
                        "رسالة التقديم",
                        key=f"cover_{job['id']}"
                    )

                    if st.button("تقديم للوظيفة", key=f"apply_{job['id']}"):
                        try:
                            old = (
                                supabase.table("applications")
                                .select("id")
                                .eq("job_id", job["id"])
                                .eq("applicant_id", uid)
                                .execute()
                            ).data or []

                            if old:
                                st.warning("سبق أن قدمت لهذه الوظيفة.")
                            else:
                                supabase.table("applications").insert({
                                    "job_id": job["id"],
                                    "applicant_id": uid,
                                    "cover_letter": cover,
                                    "status": "pending"
                                }).execute()
                                st.success("تم إرسال طلبك بنجاح.")
                        except Exception as e:
                            st.error(f"تعذر إرسال الطلب: {e}")

        if not jobs:
            st.info("لا توجد وظائف مطابقة لبحثك حالياً.")

    except Exception as e:
        st.error(f"تعذر تحميل الوظائف: {e}")


# -----------------------------
# 12. المهارات والمطابقة
# -----------------------------

elif selected_page == "مهاراتي والمطابقة":
    st.title("المهارات والمطابقة الذكية")

    try:
        skills = (
            supabase.table("skills")
            .select("*")
            .order("name")
            .execute()
        ).data or []

        if not skills:
            st.info("لم تتم إضافة المهارات إلى قاعدة البيانات بعد.")
        else:
            skill_names = [s["name"] for s in skills]
            chosen = st.multiselect(
                "اختر مهاراتك",
                skill_names
            )

            if st.button("حفظ مهاراتي"):
                st.session_state.my_skills = chosen
                st.success("تم حفظ اختيارك لهذه الجلسة.")

            jobs = (
                supabase.table("jobs")
                .select("*")
                .eq("status", "published")
                .execute()
            ).data or []

            if chosen:
                st.subheader("نتائج التوافق")
                results = []

                for job in jobs:
                    text = (
                        safe_text(job.get("title")) + " " +
                        safe_text(job.get("description"))
                    ).lower()

                    matched = [
                        skill for skill in chosen
                        if skill.lower() in text
                    ]

                    score = round((len(matched) / len(chosen)) * 100)
                    results.append((score, job, matched))

                results.sort(key=lambda x: x[0], reverse=True)

                for score, job, matched in results:
                    with st.container(border=True):
                        st.subheader(job.get("title", "وظيفة"))
                        st.progress(score / 100)
                        st.write(f"نسبة التوافق التقريبية: **{score}%**")
                        st.write(
                            "المهارات المتطابقة: " +
                            (", ".join(matched) if matched else "لا يوجد تطابق نصي")
                        )

                st.caption(
                    "هذه مطابقة أولية تعتمد على ظهور أسماء المهارات في وصف الوظيفة، "
                    "وليست نموذج تعلم آلي مدرباً."
                )
            else:
                st.info("اختر مهاراتك لعرض الوظائف الأقرب إليها.")

    except Exception as e:
        st.error(f"تعذر تنفيذ المطابقة: {e}")


# -----------------------------
# 13. طلبات الباحث
# -----------------------------

elif selected_page == "طلباتي":
    st.title("طلبات التقديم الخاصة بي")

    try:
        applications = (
            supabase.table("applications")
            .select("*")
            .eq("applicant_id", uid)
            .order("created_at", desc=True)
            .execute()
        ).data or []

        if not applications:
            st.info("لم تقدم على أي وظيفة حتى الآن.")
        else:
            job_ids = list(set(a["job_id"] for a in applications))
            jobs = (
                supabase.table("jobs")
                .select("id,title,location")
                .in_("id", job_ids)
                .execute()
            ).data or []

            job_map = {j["id"]: j for j in jobs}

            for application in applications:
                job = job_map.get(application["job_id"], {})
                with st.container(border=True):
                    st.subheader(job.get("title", "وظيفة"))
                    st.write("الموقع: " + safe_text(job.get("location")))
                    st.write("حالة الطلب: " + safe_text(application.get("status")))

    except Exception as e:
        st.error(f"تعذر تحميل الطلبات: {e}")


# -----------------------------
# 14. طلبات الشركة
# -----------------------------

elif selected_page == "طلبات التقديم":
    st.title("طلبات المتقدمين")

    try:
        company = (
            supabase.table("companies")
            .select("id")
            .eq("owner_id", uid)
            .limit(1)
            .execute()
        ).data or []

        if not company:
            st.info("أنشئ ملف الشركة أولاً.")
        else:
            jobs = (
                supabase.table("jobs")
                .select("id,title")
                .eq("company_id", company[0]["id"])
                .execute()
            ).data or []

            job_ids = [j["id"] for j in jobs]
            job_map = {j["id"]: j["title"] for j in jobs}

            if not job_ids:
                st.info("لم تنشر وظائف بعد.")
            else:
                applications = (
                    supabase.table("applications")
                    .select("*")
                    .in_("job_id", job_ids)
                    .order("created_at", desc=True)
                    .execute()
                ).data or []

                applicant_ids = list(set(
                    a["applicant_id"] for a in applications
                ))

                profiles = []
                if applicant_ids:
                    profiles = (
                        supabase.table("profiles")
                        .select("id,full_name,phone,location,headline")
                        .in_("id", applicant_ids)
                        .execute()
                    ).data or []

                profile_map = {p["id"]: p for p in profiles}

                for app in applications:
                    person = profile_map.get(app["applicant_id"], {})

                    with st.container(border=True):
                        st.subheader(person.get("full_name", "متقدم"))
                        st.write("الوظيفة: " + job_map.get(app["job_id"], ""))
                        st.write("المسمى: " + safe_text(person.get("headline")))
                        st.write("الهاتف: " + safe_text(person.get("phone")))
                        st.write("رسالة التقديم: " + safe_text(app.get("cover_letter")))

                        status = st.selectbox(
                            "حالة الطلب",
                            ["pending", "reviewing", "shortlisted", "accepted", "rejected"],
                            index=[
                                "pending", "reviewing", "accepted", "rejected"
                            ].index(app.get("status", "pending"))
                            if app.get("status") in [
                                "pending", "reviewing", "accepted", "rejected"
                            ] else 0,
                            key=f"app_status_{app['id']}"
                        )

                        if st.button("حفظ حالة الطلب", key=f"save_app_{app['id']}"):
                            supabase.table("applications").update({
                                "status": status,
                                "updated_at": datetime.now(timezone.utc).isoformat()
                            }).eq("id", app["id"]).execute()

                            st.success("تم تحديث حالة الطلب.")
                            st.rerun()

    except Exception as e:
        st.error(f"تعذر تحميل طلبات المتقدمين: {e}")


# -----------------------------
# 15. تذييل
# -----------------------------

st.sidebar.divider()
st.sidebar.caption("CareerBridge AI | Yemen")
st.sidebar.caption("منصة الربط الذكي بين الخريجين وأصحاب العمل")
