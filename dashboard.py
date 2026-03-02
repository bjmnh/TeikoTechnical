import streamlit as st
import sqlite3
import pandas as pd
from PIL import Image
import os

st.set_page_config(page_title="Loblaw Bio Analysis", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f0f2f6 0%, #ffffff 100%);
    }
    [data-testid="stMetricValue"] {
        color: #007BFF; 
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Loblaw Bio Immune Cell Population Analysis")

@st.cache_data
def load_data(query):
    conn = sqlite3.connect('clinical_trial.db')
    df = pd.read_sql(query, conn)
    conn.close()
    return df

try:
    df_summary = load_data("SELECT * FROM summary_table")
except Exception as e:
    st.error("Database not found. Please run the pipeline first.")
    st.stop()

st.header("Initial Analysis - Data Overview")
col1, col2 = st.columns(2)
with col1:
    cell_filter = st.multiselect("Filter by Cell Population:", options=df_summary['population'].unique(), default=df_summary['population'].unique())
with col2:
    sample_search = st.text_input("Search Sample ID:", "")

filtered_df = df_summary[df_summary['population'].isin(cell_filter)]
if sample_search:
    filtered_df = filtered_df[filtered_df['sample'].str.contains(sample_search, case=False)]
st.dataframe(filtered_df, width='stretch', hide_index=True)

st.divider()

st.header("Statistical Analysis")
col_img, col_stat = st.columns([3, 2])

with col_img:
    if os.path.exists('boxplot_miraclib_melanoma.png'):
        image = Image.open('boxplot_miraclib_melanoma.png')
        st.image(image, caption='Cell Population Frequencies: Responders vs Non-Responders', width='stretch')
    else:
        st.warning("Boxplot not found.")

with col_stat:
    st.subheader("T-Test Significance Results")
    if os.path.exists('Statistical_Analysis.txt'):
        with open('Statistical_Analysis.txt', 'r') as f:
            lines = f.readlines()
        
        parsed_stats = []
        for line in lines:
            if line.startswith("-"):
                parts = line.replace("- ", "").split(":")
                pop_name = parts[0].strip()
                p_val_raw = parts[1].split("(")[0].replace("p-value =", "").strip()
                sig_val = "Yes" if "Significant: Yes" in line else "No"
                parsed_stats.append({"Population": pop_name, "P-Value": float(p_val_raw), "Significant": sig_val})
        
        stats_df = pd.DataFrame(parsed_stats)

        def highlight_sig(row):
            return ['background-color: #d4edda' if row.Significant == "Yes" else '' for _ in row]

        st.dataframe(stats_df.style.apply(highlight_sig, axis=1).hide(axis='index'), width='stretch')
    else:
        st.warning("Statistical analysis file not found.")

st.divider()

st.header("Data Subset Analysis")
st.subheader("Baseline Melanoma PBMC (Miraclib Treated)")

query_baseline = """
    SELECT s.sample, sub.project, sub.subject, sub.response, sub.sex, st.population, st.count
    FROM samples s
    JOIN subjects sub ON s.subject = sub.subject
    JOIN summary_table st ON s.sample = st.sample
    WHERE sub.condition = 'melanoma' 
      AND sub.treatment = 'miraclib' 
      AND s.sample_type = 'PBMC' 
      AND s.time_from_treatment_start = 0
"""
df_baseline = load_data(query_baseline)

unique_subjects = df_baseline[['subject', 'response', 'sex', 'project']].drop_duplicates()
unique_samples = df_baseline[['sample', 'project']].drop_duplicates()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Samples", len(unique_samples))
m2.metric("Total Subjects", len(unique_subjects))
m3.metric("Responders (Y/N)", f"{len(unique_subjects[unique_subjects['response'] == 'yes'])} / {len(unique_subjects[unique_subjects['response'] == 'no'])}")
m4.metric("Sex (M/F)", f"{len(unique_subjects[unique_subjects['sex'] == 'M'])} / {len(unique_subjects[unique_subjects['sex'] == 'F'])}")

sum_col1, sum_col2 = st.columns(2)
with sum_col1:
    st.write("**Samples per Project:**")
    project_counts = unique_samples['project'].value_counts().reset_index()
    project_counts.columns = ['Project', 'Sample Count']
    st.dataframe(project_counts, width='stretch', hide_index=True)

with sum_col2:
    st.write("**Subject Breakdown:**")
    demo_df = pd.DataFrame({
        "Attribute": ["Responders", "Non-Responders", "Males", "Females"],
        "Count": [
            len(unique_subjects[unique_subjects['response'] == 'yes']),
            len(unique_subjects[unique_subjects['response'] == 'no']),
            len(unique_subjects[unique_subjects['sex'] == 'M']),
            len(unique_subjects[unique_subjects['sex'] == 'F'])
        ]
    })
    st.dataframe(demo_df, width='stretch', hide_index=True)

with st.expander("View Filtered Subset Metadata", expanded=True):
    st.dataframe(df_baseline, width='stretch', hide_index=True)