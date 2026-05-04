import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# --- 1. PAGE CONFIGURATION & BRANDING ---
st.set_page_config(page_title="M&E Data Cleaner & Reporter", page_icon="📊", layout="wide")

st.markdown("""
<style>
    /* Clean background */
    .stApp { background-color: #f4f7f6; }
    
    /* Strong, readable metrics */
    div[data-testid="stMetricValue"] { color: #2E4053 !important; font-weight: 900; }
    div[data-testid="stMetricLabel"] { color: #5D6D7E !important; font-weight: bold; font-size: 1.1rem; }
    
    /* White, highly readable alert boxes */
    div[data-testid="stAlert"] { 
        background-color: #ffffff !important;
        border-radius: 8px !important;
        border-left: 5px solid #1ABC9C !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1) !important;
    }
    div[data-testid="stAlert"] p { color: #1e1e1e !important; font-size: 1.05rem !important; }
</style>
""", unsafe_allow_html=True)

# --- 2. DEMO DATA GENERATOR ---
def generate_messy_data():
    np.random.seed(42)
    names = [' ali khan ', 'sara ahmed', 'Usman tariq', '  fatima NOOR', 'bilal', 'Ayesha', np.nan, 'ZAINAB', 'omer  ', 'Hassan']
    regions = ['Islamabad', 'Lahore', '  islamabad', 'Karachi', 'lahore ', 'ISB', 'KHI', 'LHE', np.nan, 'Islamabad']
    pre_scores = np.random.uniform(40, 75, 10).tolist()
    pre_scores[2] = np.nan # Inject missing data
    post_scores = np.random.uniform(60, 95, 10).tolist()
    post_scores[7] = np.nan
    attendance = ['Present', ' present ', 'Absent', 'P', 'A', 'Present', 'present', 'absent', np.nan, 'P']
    
    df = pd.DataFrame({
        'Participant_Name': np.random.choice(names, 50),
        'Region': np.random.choice(regions, 50),
        'Pre_Training_Score': np.random.choice(pre_scores, 50),
        'Post_Training_Score': np.random.choice(post_scores, 50),
        'Attendance_Status': np.random.choice(attendance, 50)
    })
    return df

# --- 3. DATA CLEANING ENGINE ---
def clean_data(df):
    cleaned_df = df.copy()
    
    cleaned_df['Participant_Name'] = cleaned_df['Participant_Name'].str.strip().str.title()
    cleaned_df['Region'] = cleaned_df['Region'].str.strip().str.title()
    cleaned_df['Region'] = cleaned_df['Region'].replace({'Isb': 'Islamabad', 'Khi': 'Karachi', 'Lhe': 'Lahore'})
    
    cleaned_df['Attendance_Status'] = cleaned_df['Attendance_Status'].str.strip().str.title()
    cleaned_df['Attendance_Status'] = cleaned_df['Attendance_Status'].replace({'P': 'Present', 'A': 'Absent'})
    
    cleaned_df['Participant_Name'] = cleaned_df['Participant_Name'].fillna('Unknown Participant')
    cleaned_df['Region'] = cleaned_df['Region'].fillna('Unassigned')
    cleaned_df['Attendance_Status'] = cleaned_df['Attendance_Status'].fillna('Not Recorded')
    
    cleaned_df['Pre_Training_Score'] = cleaned_df['Pre_Training_Score'].fillna(cleaned_df['Pre_Training_Score'].median()).round(1)
    cleaned_df['Post_Training_Score'] = cleaned_df['Post_Training_Score'].fillna(cleaned_df['Post_Training_Score'].median()).round(1)
    
    cleaned_df['Score_Improvement'] = cleaned_df['Post_Training_Score'] - cleaned_df['Pre_Training_Score']
    return cleaned_df

# --- 4. SIDEBAR & FILE UPLOAD ---
with st.sidebar:
    st.markdown("### ⚙️ M&E Operations")
    st.info("Upload raw skills training data (CSV) or generate a messy demo dataset to test the cleaning engine.")
    
    uploaded_file = st.file_uploader("Upload Raw Data (CSV)", type="csv")
    use_demo = st.button("Generate Messy Demo Data")
    st.markdown("---")
    st.caption("Developed by Lokesh Kumar | Skills Development IT")

# --- 5. MAIN DASHBOARD ---
st.markdown("<h1 style='text-align: center; color: #2C3E50;'>📈 Skills Dev: M&E Reporting Portal</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #7F8C8D; font-size: 1.2rem;'>Automated Data Cleaning & Stakeholder Analytics</p>", unsafe_allow_html=True)
st.write("")

raw_data = None

if uploaded_file is not None:
    raw_data = pd.read_csv(uploaded_file)
elif use_demo:
    raw_data = generate_messy_data()

if raw_data is not None:
    st.markdown("### 🔴 Step 1: Raw (Messy) Data Input")
    st.dataframe(raw_data.head(), use_container_width=True)
    
    with st.spinner("Cleaning data, standardizing formats, and calculating metrics..."):
        clean_df = clean_data(raw_data)
        
    st.markdown("---")
    st.markdown("### 🟢 Step 2: Cleaned Data & Automated Insights")
    st.success("✅ **Data Processing Complete:** Missing values handled, names capitalized, regions standardized, and 'Score Improvement' metric calculated.")
    
    # --- NEW: INTERACTIVE M&E FILTERS ---
    regions_list = clean_df['Region'].unique().tolist()
    selected_regions = st.multiselect("📍 **Filter by Region:**", options=regions_list, default=regions_list)
    
    filtered_df = clean_df[clean_df['Region'].isin(selected_regions)]
    
    if not filtered_df.empty:
        # Analytics Metrics
        col1, col2, col3 = st.columns(3)
        avg_improvement = filtered_df['Score_Improvement'].mean()
        attendance_rate = (len(filtered_df[filtered_df['Attendance_Status'] == 'Present']) / len(filtered_df)) * 100
        
        with col1:
            st.metric(label="👥 Filtered Participants", value=len(filtered_df))
        with col2:
            st.metric(label="📈 Avg. Score Improvement", value=f"+{avg_improvement:.1f} pts")
        with col3:
            st.metric(label="✅ Attendance Rate", value=f"{attendance_rate:.1f}%")
            
        st.write("")
        
        # --- NEW: AUTOMATED EXECUTIVE SUMMARY ---
        summary_text = f"Based on the filtered data for **{len(selected_regions)} region(s)**, the training initiative reached **{len(filtered_df)} participants** with an attendance rate of **{attendance_rate:.1f}%**. "
        if avg_improvement > 15:
            summary_text += f"The curriculum was highly effective, yielding a strong average knowledge increase of **{avg_improvement:.1f} points** per participant."
        else:
            summary_text += f"While there was a knowledge increase of **{avg_improvement:.1f} points**, curriculum review is recommended to boost future retention."
            
        st.info(f"📝 **Automated M&E Takeaway:** {summary_text}")
        
        # Visualizations
        v_col1, v_col2 = st.columns(2)
        
        with v_col1:
            st.markdown("**Pre vs. Post Training Averages**")
            avg_scores = pd.DataFrame({
                'Stage': ['Pre-Training', 'Post-Training'],
                'Score': [filtered_df['Pre_Training_Score'].mean(), filtered_df['Post_Training_Score'].mean()]
            })
            bar_chart = alt.Chart(avg_scores).mark_bar(cornerRadiusEnd=4, size=60, color='#3498DB').encode(
                x=alt.X('Stage:N', sort=None, title=''),
                y=alt.Y('Score:Q', title='Average Score'),
                tooltip=['Stage', 'Score']
            ).properties(height=300)
            st.altair_chart(bar_chart, use_container_width=True)
            
        with v_col2:
            st.markdown("**Attendance Distribution**")
            attendance_counts = filtered_df['Attendance_Status'].value_counts().reset_index()
            attendance_counts.columns = ['Status', 'Count']
            pie_chart = alt.Chart(attendance_counts).mark_arc(innerRadius=50).encode(
                theta=alt.Theta(field="Count", type="quantitative"),
                color=alt.Color(field="Status", type="nominal", scale=alt.Scale(domain=['Present', 'Absent', 'Not Recorded'], range=['#2ECC71', '#E74C3C', '#95A5A6'])),
                tooltip=['Status', 'Count']
            ).properties(height=300)
            st.altair_chart(pie_chart, use_container_width=True)

        # Download Section
        st.markdown("### 📥 Step 3: Export Filtered M&E Report")
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Cleaned Report (CSV)",
            data=csv,
            file_name='Cleaned_ME_Filtered_Report.csv',
            mime='text/csv',
        )
    else:
        st.warning("No data matches the selected filters. Please select at least one region.")
else:
    st.info("👈 Please use the sidebar to upload a file or generate demo data to begin.")