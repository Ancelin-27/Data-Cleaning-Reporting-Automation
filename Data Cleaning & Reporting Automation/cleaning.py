
import pandas as pd

def clean_data(df):

    df = df.copy()

    # Count missing values before cleaning
    missing_values = df.isnull().sum().sum()

    # Count duplicates before removing
    duplicates = df.duplicated().sum()

    # Remove duplicate records
    df = df.drop_duplicates()

    # Handle missing values
    for column in df.columns:

        if df[column].isnull().sum() > 0:

            if pd.api.types.is_numeric_dtype(df[column]):

                median_value = df[column].median()

                df[column] = df[column].fillna(median_value)

            else:

                df[column] = df[column].fillna("Unknown")

    # Remove extra spaces from text columns
    for column in df.select_dtypes(include="object").columns:

        df[column] = df[column].str.strip()

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.replace(" ", "_")
    )

    return df, duplicates, missing_values


def data_quality_report(df):

    quality = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        )
    })

    return quality

