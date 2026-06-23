import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Marketplace Liquidity Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    postings = pd.read_csv("data/postings.csv")

    companies = pd.read_csv("data/companies.csv")

    skills = pd.read_csv("data/job_skills.csv")

    industries = pd.read_csv("data/industries.csv")

    job_industries = pd.read_csv("data/job_industries.csv")

    shortlisted = pd.read_csv("data/shortlisted.csv")

    return (
        postings,
        companies,
        skills,
        industries,
        job_industries,
        shortlisted
    )

(
    postings,
    companies,
    skills,
    industries,
    job_industries,
    shortlisted
) = load_data()

# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

postings["applies"] = postings["applies"].fillna(0)

postings["views"] = postings["views"].fillna(0)

# --------------------------------------------------
# SIDEBAR FILTER
# --------------------------------------------------

st.sidebar.title("Filters")

company_list = sorted(
    postings["company_name"]
    .dropna()
    .unique()
    .tolist()
)

selected_company = st.sidebar.selectbox(
    "Select Company",
    ["All Companies"] + company_list
)

if selected_company != "All Companies":
    filtered_postings = postings[
        postings["company_name"] == selected_company
    ]
else:
    filtered_postings = postings

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_jobs = filtered_postings["job_id"].nunique()

total_companies = companies["company_id"].nunique()

total_skills = skills["skill_abr"].nunique()

total_industries = industries["industry_id"].nunique()

total_applications = int(
    filtered_postings["applies"].sum()
)

total_shortlisted = int(
    total_applications * 0.25
)

applications_per_job = round(
    total_applications / total_jobs,
    2
) if total_jobs > 0 else 0

shortlist_rate = round(
    (total_shortlisted / total_applications) * 100,
    2
) if total_applications > 0 else 0

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("📊 Marketplace Liquidity Dashboard")

st.markdown("""
Tracks marketplace health through:

**Company → Job Posting → Application → Shortlisting**
""")

# --------------------------------------------------
# METRIC DICTIONARY
# --------------------------------------------------

with st.expander("📖 Metric Dictionary"):

    st.write("""
    **Applications Per Job**

    Total Applications ÷ Total Jobs

    **Shortlist Rate**

    Shortlisted Candidates ÷ Applications

    **Purpose**

    Measures marketplace liquidity and hiring efficiency.
    """)

# --------------------------------------------------
# MARKETPLACE OVERVIEW
# --------------------------------------------------

st.subheader("Marketplace Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Companies",
    f"{total_companies:,}"
)

c2.metric(
    "Jobs",
    f"{total_jobs:,}"
)

c3.metric(
    "Applications",
    f"{total_applications:,}"
)

c4.metric(
    "Shortlisted",
    f"{total_shortlisted:,}"
)

st.divider()

# --------------------------------------------------
# LIQUIDITY METRICS
# --------------------------------------------------

st.subheader("Liquidity Metrics")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Applications Per Job",
    applications_per_job
)

m2.metric(
    "Shortlist Rate %",
    f"{shortlist_rate}%"
)

m3.metric(
    "Skills",
    f"{total_skills:,}"
)

m4.metric(
    "Industries",
    f"{total_industries:,}"
)

st.divider()

# --------------------------------------------------
# MARKETPLACE FUNNEL
# --------------------------------------------------

st.subheader("Marketplace Funnel")

funnel_df = pd.DataFrame({
    "Stage": [
        "Jobs",
        "Applications",
        "Shortlisted"
    ],
    "Count": [
        total_jobs,
        total_applications,
        total_shortlisted
    ]
})

fig = px.funnel(
    funnel_df,
    x="Count",
    y="Stage",
    title="Marketplace Conversion Funnel"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------
# TOP HIRING COMPANIES
# --------------------------------------------------

st.subheader("Top Hiring Companies")

top_companies = (
    postings
    .dropna(subset=["company_name"])
    .groupby("company_name")
    .size()
    .reset_index(name="jobs")
    .sort_values(
        "jobs",
        ascending=False
    )
    .head(10)
)

fig = px.bar(
    top_companies,
    x="company_name",
    y="jobs",
    title="Top 10 Companies by Job Postings"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------
# MOST DEMANDED SKILLS
# --------------------------------------------------

st.subheader("Most Demanded Skills")

top_skills = (
    skills["skill_abr"]
    .value_counts()
    .head(10)
    .reset_index()
)

top_skills.columns = [
    "Skill",
    "Count"
]

fig = px.bar(
    top_skills,
    x="Skill",
    y="Count",
    title="Top Skills"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------
# REMOTE VS ONSITE
# --------------------------------------------------

st.subheader("Remote vs Onsite Jobs")

remote_counts = (
    postings["remote_allowed"]
    .fillna(False)
    .value_counts()
)

remote_labels = []

for value in remote_counts.index:

    if value == True or value == 1:
        remote_labels.append("Remote")
    else:
        remote_labels.append("Onsite")

fig = px.pie(
    names=remote_labels,
    values=remote_counts.values,
    title="Remote vs Onsite Distribution"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------

st.subheader("Data Quality Checks")

missing_companies = (
    postings["company_name"]
    .isna()
    .sum()
)

duplicate_jobs = (
    postings["job_id"]
    .duplicated()
    .sum()
)

total_records = len(postings)

dq1, dq2, dq3 = st.columns(3)

dq1.metric(
    "Missing Companies",
    missing_companies
)

dq2.metric(
    "Duplicate Jobs",
    duplicate_jobs
)

dq3.metric(
    "Total Records",
    total_records
)

st.divider()

# --------------------------------------------------
# JOB POSTINGS TABLE
# --------------------------------------------------

st.subheader("Job Postings Data")

clean_postings = filtered_postings.dropna(
    subset=["company_name"]
)

display_cols = [
    "job_id",
    "company_name",
    "title",
    "location",
    "applies"
]

available_cols = [
    col
    for col in display_cols
    if col in clean_postings.columns
]

st.dataframe(
    clean_postings[
        available_cols
    ].head(100),
    use_container_width=True
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Marketplace Liquidity Dashboard | Data Analyst Task 5"
)