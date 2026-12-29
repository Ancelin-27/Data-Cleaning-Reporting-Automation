
import streamlit as st
import pandas as pd
import plotly.express as px

from cleaning import clean_data, data_quality_report
from reporting import generate_report, generate_excel_report


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Data Cleaning & Reporting Automation",
    page_icon="📊",
    layout="wide"
)


# --------------------------------
# DARK THEME STYLING
# --------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #101827;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #172337;
}

h1, h2, h3, p, label {
    color: white !important;
}

div[data-testid="stMetric"] {
    background-color: #1e293b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# TITLE
# --------------------------------

st.title("📊 Data Cleaning & Reporting Automation")

st.write(
    "Automate data preprocessing, cleaning and report generation."
)

st.divider()


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Section",
    ["Dashboard", "Data Cleaning", "Data Analysis", "Reports"]
)


# --------------------------------
# FILE UPLOAD
# --------------------------------

st.sidebar.subheader("Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel",
    type=["csv", "xlsx"]
)


# --------------------------------
# LOAD DATASET
# --------------------------------

try:

    if uploaded_file is not None:

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)

        else:
            df = pd.read_excel(uploaded_file)

        file_name = uploaded_file.name

    else:

        df = pd.read_csv("dataset/sample_data.csv")
        file_name = "sample_data.csv"

except Exception as e:

    st.error(f"Unable to load dataset: {e}")
    st.stop()


# --------------------------------
# SESSION STATE
# --------------------------------

if "file_name" not in st.session_state:
    st.session_state.file_name = None

if st.session_state.file_name != file_name:

    st.session_state.original_data = df.copy()
    st.session_state.cleaned_data = None
    st.session_state.file_name = file_name

df = st.session_state.original_data.copy()


# --------------------------------
# DASHBOARD
# --------------------------------

if page == "Dashboard":

    st.header("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", len(df))

    col2.metric("Total Columns", len(df.columns))

    col3.metric("Missing Values", df.isnull().sum().sum())

    col4.metric("Duplicates", df.duplicated().sum())

    st.subheader("Dataset Preview")

    st.dataframe(df, use_container_width=True)

    st.subheader("Missing Values by Column")

    missing = df.isnull().sum()

    missing_df = pd.DataFrame({
        "Column": missing.index,
        "Missing Values": missing.values
    })

    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values",
        title="Missing Values Analysis",
        color="Missing Values",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------
# DATA CLEANING
# --------------------------------

elif page == "Data Cleaning":

    st.header("Data Cleaning")

    st.subheader("Original Dataset")

    st.dataframe(df, use_container_width=True)

    if st.button("Clean Dataset"):

        cleaned_df, duplicates, missing = clean_data(df)

        st.session_state.cleaned_data = cleaned_df

        st.success("Dataset cleaned successfully!")

        st.write("Duplicates Removed:", duplicates)

        st.write("Missing Values Handled:", missing)

    cleaned_df = st.session_state.cleaned_data

    if cleaned_df is not None:

        st.subheader("Cleaned Dataset")

        st.dataframe(
            cleaned_df,
            use_container_width=True
        )

        st.download_button(
            label="Download Cleaned CSV",
            data=cleaned_df.to_csv(index=False),
            file_name="cleaned_data.csv",
            mime="text/csv"
        )

    # DATA QUALITY REPORT

    st.divider()

    st.subheader("Data Quality Report")

    quality_df = data_quality_report(df)

    st.dataframe(
        quality_df,
        use_container_width=True
    )

    st.download_button(
        label="Download Data Quality Report",
        data=quality_df.to_csv(index=False),
        file_name="data_quality_report.csv",
        mime="text/csv"
    )


# --------------------------------
# DATA ANALYSIS
# --------------------------------

elif page == "Data Analysis":

    st.header("Data Analysis")

    analysis_df = st.session_state.cleaned_data

    if analysis_df is None:
        analysis_df = df.copy()

    st.subheader("Statistical Summary")

    st.dataframe(
        analysis_df.describe(),
        use_container_width=True
    )

    numeric_columns = analysis_df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        selected_column = st.selectbox(
            "Select Column",
            numeric_columns
        )

        fig = px.histogram(
            analysis_df,
            x=selected_column,
            title=f"Distribution of {selected_column}",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    if "Category" in analysis_df.columns:

        category_data = (
            analysis_df["Category"]
            .value_counts()
            .reset_index()
        )

        category_data.columns = ["Category", "Count"]

        fig = px.pie(
            category_data,
            names="Category",
            values="Count",
            title="Category Distribution",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# --------------------------------
# AUTOMATED REPORTS
# --------------------------------

elif page == "Reports":

  
    st.header("Automated Reports")

    cleaned_df = st.session_state.cleaned_data

    if cleaned_df is None:
        cleaned_df = df.copy()

    report, summary = generate_report(cleaned_df)

    st.subheader("Dataset Report")

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Records",
        report["Total Records"]
    )

    col2.metric(
        "Total Columns",
        report["Total Columns"]
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Missing Values",
        report["Missing Values"]
    )

    col4.metric(
        "Duplicate Records",
        report["Duplicate Records"]
    )

    st.subheader("Statistical Summary")

    st.dataframe(
        summary,
        use_container_width=True
    )

    report_df = pd.DataFrame(
        list(report.items()),
        columns=["Metric", "Value"]
    )

    st.download_button(
        label="Download Report CSV",
        data=report_df.to_csv(index=False),
        file_name="data_report.csv",
        mime="text/csv"
    )

    st.download_button(
        label="Download Statistical Summary",
        data=summary.to_csv(),
        file_name="statistical_summary.csv",
        mime="text/csv"
    )
    
    st.divider()

    st.subheader("Excel Report Generation")

    excel_file = generate_excel_report(
        df,
        cleaned_df
    )

    st.download_button(
        label="Download Complete Excel Report",
        data=excel_file,
        file_name="Data_Cleaning_Complete_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.success("Your Excel report is ready!")



# --------------------------------
# SIDEBAR FOOTER
# --------------------------------

st.sidebar.success("Data Automation Ready!")


