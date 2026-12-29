
import pandas as pd
from io import BytesIO


def generate_report(df):

    if df is None:
        raise ValueError("No dataset available.")

    total_records = len(df)
    total_columns = len(df.columns)

    summary = df.describe()

    missing_values = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()

    report = {
        "Total Records": total_records,
        "Total Columns": total_columns,
        "Missing Values": missing_values,
        "Duplicate Records": duplicates
    }

    return report, summary


def generate_excel_report(original_df, cleaned_df):

    output = BytesIO()

    quality_df = pd.DataFrame({
        "Column": original_df.columns,
        "Data Type": original_df.dtypes.astype(str).values,
        "Missing Values": original_df.isnull().sum().values,
        "Missing Percentage": (
            original_df.isnull().mean().values * 100
        )
    })

    report, summary = generate_report(cleaned_df)

    report_df = pd.DataFrame(
        list(report.items()),
        columns=["Metric", "Value"]
    )

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        cleaned_df.to_excel(
            writer,
            sheet_name="Cleaned Data",
            index=False
        )

        quality_df.to_excel(
            writer,
            sheet_name="Data Quality",
            index=False
        )

        report_df.to_excel(
            writer,
            sheet_name="Summary Report",
            index=False
        )

        summary.to_excel(
            writer,
            sheet_name="Statistics"
        )

    output.seek(0)

    return output.getvalue()

