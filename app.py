import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Tech Salary & Analytics Dashboard",
    page_icon="💼",
    layout="wide"
)

st.title("💼 Global Data & Tech Salary Insights")
st.markdown("Automated mini-analytics tracking tech salaries, remote work distributions, and experience levels.")

# 2. Extract Data (Public Dataset)
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/arminnorouzi/sparkml/main/Data/ds_salaries.csv"
    df = pd.read_csv(url)
    
    # Map experience codes to human-readable labels
    exp_map = {
        'EN': 'Entry-Level',
        'MI': 'Mid-Level',
        'SE': 'Senior-Level',
        'EX': 'Executive-Level'
    }
    df['experience_level'] = df['experience_level'].map(exp_map)
    return df

df = load_data()

# 3. Sidebar Filters
st.sidebar.header("Filter Results")
selected_exp = st.sidebar.multiselect(
    "Experience Level",
    options=df['experience_level'].unique(),
    default=df['experience_level'].unique()
)

# Filter Dataframe
filtered_df = df[df['experience_level'].isin(selected_exp)]

# 4. Top KPI Metrics
col1, col2, col3, col4 = st.columns(4)

avg_salary = int(filtered_df['salary_in_usd'].mean())
max_salary = int(filtered_df['salary_in_usd'].max())
total_roles = len(filtered_df)
remote_pct = int((filtered_df['remote_ratio'] == 100).mean() * 100)

col1.metric("Average Salary (USD)", f"${avg_salary:,}")
col2.metric("Highest Salary (USD)", f"${max_salary:,}")
col3.metric("Roles Analyzed", f"{total_roles:,}")
col4.metric("Fully Remote Roles", f"{remote_pct}%")

st.divider()

# 5. Visualizations
c1, c2 = st.columns(2)

with c1:
    st.subheader("Top 10 Highest Paying Roles")
    top_roles = filtered_df.groupby('job_title')['salary_in_usd'].median().nlargest(10).reset_index()
    fig1 = px.bar(
        top_roles, 
        x='salary_in_usd', 
        y='job_title', 
        orientation='h',
        color='salary_in_usd',
        color_continuous_scale='Viridis',
        labels={'salary_in_usd': 'Median Salary ($)', 'job_title': 'Job Title'}
    )
    fig1.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    st.subheader("Salary Breakdown by Experience")
    fig2 = px.box(
        filtered_df, 
        x='experience_level', 
        y='salary_in_usd',
        color='experience_level',
        labels={'salary_in_usd': 'Salary ($)', 'experience_level': 'Level'}
    )
    st.plotly_chart(fig2, use_container_width=True)

# 6. Raw Data View
with st.expander("🔍 View Raw Dataset"):
    st.dataframe(filtered_df)