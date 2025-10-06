import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Patient Demographics Dashboard",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --- DATA LOADING AND CACHING ---
@st.cache_data
def load_data(filepath):
    """Loads the patient data from a CSV file."""
    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        st.error(f"Error: The file '{filepath}' was not found. Please make sure it's in the same directory.")
        return None


# Load the data
df = load_data("cleaned_patient_demographics.csv")

if df is not None:
    # --- SIDEBAR FOR FILTERS ---
    st.sidebar.header("Dashboard Filters")

    # Location Filter
    locations = df['location'].unique()
    selected_locations = st.sidebar.multiselect(
        "Select Patient Location",
        options=locations,
        default=locations
    )

    # Gender Filter
    genders = df['gender'].unique()
    selected_genders = st.sidebar.multiselect(
        "Select Gender",
        options=genders,
        default=genders
    )

    # Age Range Filter
    min_age, max_age = int(df['age'].min()), int(df['age'].max())
    selected_age_range = st.sidebar.slider(
        "Select Age Range",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age)
    )

    # --- FILTERING DATA BASED ON SELECTION ---
    df_filtered = df[
        df['location'].isin(selected_locations) &
        df['gender'].isin(selected_genders) &
        (df['age'] >= selected_age_range[0]) &
        (df['age'] <= selected_age_range[1])
        ]

    # --- MAIN DASHBOARD ---
    st.title("🩺 Patient Demographics Analysis")
    st.markdown("This interactive dashboard provides an analysis of patient demographics and key health metrics.")
    st.markdown("---")

    # --- NEW: DATA INSPECTOR ---
    with st.expander("Data Inspector: Click here to see all column names from your file"):
        st.write("Use this list to find the correct column names for your dataset.")
        st.write(df.columns.tolist())

    st.markdown("---")

    # --- KEY METRICS (KPIs) ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Patients", value=df_filtered.shape[0])
    with col2:
        avg_age = df_filtered['age'].mean()
        st.metric(label="Average Age", value=f"{avg_age:.1f}")
    with col3:
        avg_bmi = df_filtered['bmi'].mean()
        st.metric(label="Average BMI", value=f"{avg_bmi:.1f}")

    st.markdown("---")

    # --- VISUALIZATIONS ---
    col1, col2 = st.columns(2)

    with col1:
        # Age Distribution
        st.subheader("Age Distribution of Patients")
        fig_age, ax_age = plt.subplots()
        sns.histplot(df_filtered['age'], kde=True, ax=ax_age, bins=20)
        ax_age.set_xlabel("Age")
        ax_age.set_ylabel("Number of Patients")
        st.pyplot(fig_age)

        # Patient Locations
        st.subheader("Patient Count by Location")
        fig_loc, ax_loc = plt.subplots()
        top_locations = df_filtered['location'].value_counts().nlargest(10)
        sns.barplot(x=top_locations.values, y=top_locations.index, ax=ax_loc, orient='h')
        ax_loc.set_xlabel("Number of Patients")
        ax_loc.set_ylabel("Location")
        st.pyplot(fig_loc)

    with col2:
        # Gender Distribution
        st.subheader("Gender Distribution")
        fig_gender, ax_gender = plt.subplots()
        gender_counts = df_filtered['gender'].value_counts()
        ax_gender.pie(gender_counts, labels=gender_counts.index, autopct='%1.1f%%', startangle=90)
        ax_gender.axis('equal')
        st.pyplot(fig_gender)

        # --- FIXED: Insurance Types Chart ---
        st.subheader("Distribution of Insurance Types")

        # <<< This line is now corrected >>>
        insurance_col = 'insurance_type'

        if insurance_col in df_filtered.columns:
            fig_ins, ax_ins = plt.subplots()
            insurance_counts = df_filtered[insurance_col].value_counts()
            sns.barplot(x=insurance_counts.index, y=insurance_counts.values, ax=ax_ins)
            ax_ins.set_xlabel("Insurance Type")
            ax_ins.set_ylabel("Number of Patients")
            plt.xticks(rotation=45)
            st.pyplot(fig_ins)
        else:
            st.warning(f"Column '{insurance_col}' not found in the data.")
            st.info("Please check the column name in the Data Inspector above and update the script.")

    st.markdown("---")
    st.subheader("Health Metrics Analysis")

    # BMI vs. Systolic Blood Pressure
    fig_bmi_bp, ax_bmi_bp = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=df_filtered, x='bmi', y='systolic', hue='gender', ax=ax_bmi_bp, alpha=0.7)
    ax_bmi_bp.set_title("BMI vs. Systolic Blood Pressure")
    st.pyplot(fig_bmi_bp)

    # --- RAW DATA TABLE ---
    with st.expander("View Filtered Patient Data Table"):
        st.dataframe(df_filtered)

else:
    st.warning("Could not load data. Please ensure 'cleaned_patient_demographics.csv' is in the correct folder.")