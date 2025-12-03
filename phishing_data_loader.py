import pandas as pd
import numpy as np

def load_and_prepare_data(file_path="meajor_preprocessed.csv"):
    """
    Loads the preprocessed email dataset, cleans it, and prepares it for
    both the XGBoost model and the Llama-3 fine-tuning.

    Args:
        file_path (str): Path to the meajor_preprocessed.csv file.

    Returns:
        tuple: A tuple containing:
            - xgb_data (pd.DataFrame): Features and labels for XGBoost.
            - llama_data (pd.DataFrame): Text and labels for Llama-3.
    """
    print(f"Loading data from {file_path}...")
    try:
        # It's a large file, so read_csv might take a while.
        # If memory becomes an issue, consider using Dask or chunking.
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None, None
    except Exception as e:
        print(f"An error occurred while loading the file: {e}")
        return None, None

    print(f"Data loaded. Total rows: {df.shape[0]}, Total columns: {df.shape[1]}")

    # --- Basic Cleaning and Preprocessing ---
    # Drop unnamed index column if it exists
    if df.columns[0] == 'Unnamed: 0':
        df = df.drop(columns=[df.columns[0]])
        print("Dropped 'Unnamed: 0' column.")

    # Handle missing values for critical text fields by replacing with empty strings
    df['subject'] = df['subject'].fillna('')
    df['body'] = df['body'].fillna('')
    print("Filled NaN values in 'subject' and 'body' with empty strings.")

    # Ensure 'label' column is numerical (0 for legitimate, 1 for phishing)
    # The current label format in the CSV is assumed to be 0 or 1.
    # If it contains string labels like 'legitimate'/'phishing', they should be mapped here.
    if df['label'].dtype == 'object':
        print("Warning: 'label' column is not numeric. Attempting to convert to int.")
        df['label'] = pd.to_numeric(df['label'], errors='coerce')
        # Drop rows where label conversion failed
        initial_rows = df.shape[0]
        df = df.dropna(subset=['label'])
        if df.shape[0] < initial_rows:
            print(f"Dropped {initial_rows - df.shape[0]} rows due to invalid 'label' values.")
    df['label'] = df['label'].astype(int)
    print("Ensured 'label' column is integer type (0 or 1).")

    # --- Prepare data for XGBoost ---
    # Selected numerical features for the XGBoost layer.
    # More feature engineering (e.g., from sender_domain, date) can be added later.
    xgb_features = [
        'url_count', 'url_length_max', 'url_length_avg', 'url_subdom_max',
        'url_subdom_avg', 'attachment_count', 'has_attachments'
        # Potentially add features derived from 'sender_domain' or 'subject' here
    ]
    
    # Filter for relevant XGBoost features and target
    # Use .copy() to avoid SettingWithCopyWarning
    xgb_data = df[xgb_features + ['label']].copy()
    
    # Fill any potential NaNs in numerical features with 0.
    # This is a simple imputation; more sophisticated methods (mean, median) can be used.
    if xgb_data.isnull().sum().sum() > 0:
        print(f"Warning: Found NaNs in XGBoost features. Filling with 0. Nulls before fill: {xgb_data.isnull().sum().sum()}")
        xgb_data = xgb_data.fillna(0)
        print(f"Nulls after fill: {xgb_data.isnull().sum().sum()}")


    # --- Prepare data for Llama-3 ---
    # Combine subject and body for LLM input
    df['full_text'] = df['subject'] + " " + df['body']
    print("Combined 'subject' and 'body' into 'full_text' for Llama-3.")

    # Filter for relevant Llama-3 text, language, and target
    llama_data = df[['full_text', 'language', 'label']].copy()
    
    # Filter out entries where 'full_text' is empty after concatenation
    initial_llama_rows = llama_data.shape[0]
    llama_data = llama_data[llama_data['full_text'].str.strip() != ''].reset_index(drop=True)
    if llama_data.shape[0] < initial_llama_rows:
        print(f"Dropped {initial_llama_rows - llama_data.shape[0]} rows from Llama-3 data due to empty 'full_text'.")

    print("Data preparation complete.")
    return xgb_data, llama_data

if __name__ == "__main__":
    # Example usage:
    # Ensure meajor_preprocessed.csv is in the same directory as this script,
    # or provide the full path.
    xgb_df, llama_df = load_and_prepare_data()

    if xgb_df is not None and llama_df is not None:
        print("\n--- XGBoost Data Sample (first 5 rows) ---")
        print(xgb_df.head())
        print(f"\nXGBoost Data Shape: {xgb_df.shape}")
        print(f"XGBoost Features: {xgb_df.columns.tolist()}")

        print("\n--- Llama-3 Data Sample (first 5 rows) ---")
        print(llama_df.head())
        print(f"\nLlama-3 Data Shape: {llama_df.shape}")
        print(f"Llama-3 Columns: {llama_df.columns.tolist()}")

        print(f"\n--- Language Distribution in Llama-3 Data ---")
        print(llama_df['language'].value_counts())
        
        print(f"\n--- Label Distribution in Llama-3 Data ---")
        print(llama_df['label'].value_counts())
