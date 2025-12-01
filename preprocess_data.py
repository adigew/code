import pandas as pd
import re
from bs4 import BeautifulSoup
import os

# --- Configuration ---
INPUT_DATA_PATH = "meajor_preprocessed.csv"
OUTPUT_FILENAME = "meajor_cleaned.csv"
OUTPUT_DATA_PATH = OUTPUT_FILENAME

def clean_text(text):
    """
    Cleans a string of text by removing HTML tags and normalizing whitespace.
    Uses the lxml parser for robustness and speed.
    """
    # Ensure text is a string
    if not isinstance(text, str):
        return ""
    try:
        # Use lxml parser for robustness against malformed HTML
        soup = BeautifulSoup(text, "lxml")
        # Get text and normalize whitespace
        cleaned_text = soup.get_text(separator=" ", strip=True)
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        return cleaned_text
    except Exception:
        # If any parsing error occurs, return an empty string
        return ""

# --- Main Preprocessing Logic ---
def main():
    """
    Main function to orchestrate the data preprocessing.
    """
    print(f"Loading dataset from: {INPUT_DATA_PATH}")

    # Load the dataset, specifying dtype for problematic columns to avoid warnings
    # Based on the EDA, many columns have mixed types, but we only need 'body' and 'label'.
    try:
        df = pd.read_csv(INPUT_DATA_PATH, usecols=['body', 'label'], low_memory=False)
        print("Dataset loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Input file not found at {INPUT_DATA_PATH}. Please ensure the file exists.")
        return
    except Exception as e:
        print(f"An error occurred during file loading: {e}")
        return

    print(f"Original dataset shape: {df.shape}")

    # Handle missing values
    print(f"\nMissing values before cleaning:\n{df.isnull().sum()}")
    df.dropna(subset=['body', 'label'], inplace=True)
    print(f"Shape after dropping missing values: {df.shape}")

    # Clean the 'body' text
    print("\nCleaning text data...")
    df['body'] = df['body'].apply(clean_text)
    print("Text cleaning complete.")

    # Save the cleaned data
    print(f"\nSaving cleaned data to: {OUTPUT_DATA_PATH}")
    try:
        df.to_csv(OUTPUT_DATA_PATH, index=False)
        print("Cleaned data saved successfully.")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

    print("\nPreprocessing complete.")


if __name__ == "__main__":
    main()

