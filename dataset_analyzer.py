import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- Configuration ---
# IMPORTANT: Update this path to your actual dataset file within the MeAJOR directory.
# For example, if your dataset is named 'phishing_emails.csv' inside MeAJOR:
# dataset_path = r"C:\Users\nesil.bor\Desktop\Folders\master\thesis\datasets\MeAJOR\phishing_emails.csv"
dataset_path = r"C:\Users\nesil.bor\Desktop\Folders\master\thesis\code\meajor_preprocessed.csv"

# Define column names if your CSV does not have a header or if you want to rename them
# For example: ['text', 'label']
text_column = 'body' # <--- IMPORTANT: Verify this is the actual column name containing email text
label_column = 'label' # <--- IMPORTANT: Verify this is the actual column name containing labels (e.g., 'phishing', 'ham', 0, 1)

# --- Data Loading ---
print(f"Attempting to load dataset from: {dataset_path}")
try:
    # Assuming CSV format. If your file is JSON, Excel, etc., change pd.read_csv to pd.read_json, pd.read_excel, etc.
    # You might also need to add encoding, delimiter, or other specific parameters.
    df = pd.read_csv(dataset_path)
    print("Dataset loaded successfully.")
    print(f"Dataset shape: {df.shape}")
except FileNotFoundError:
    print(f"Error: Dataset file not found at {dataset_path}. Please check the path and filename.")
    exit()
except Exception as e:
    print(f"An error occurred while loading the dataset: {e}")
    print("Please ensure the dataset_path, filename, and file format (e.g., CSV) are correct.")
    exit()

# --- Initial Data Inspection ---
print("\n--- Initial Data Inspection ---")
print("First 5 rows of the dataset:")
print(df.head())

print("\nDataset Info:")
df.info()

print("\nMissing values per column:")
print(df.isnull().sum())

# --- Basic EDA for Text and Labels ---
if text_column in df.columns:
    print(f"\n--- Analysis of '{text_column}' column ---")
    df['text_length'] = df[text_column].astype(str).apply(len)
    print(f"Average text length: {df['text_length'].mean():.2f}")
    print(f"Min text length: {df['text_length'].min()}")
    print(f"Max text length: {df['text_length'].max()}")

    plt.figure(figsize=(10, 6))
    sns.histplot(df['text_length'], bins=50, kde=True)
    plt.title(f'Distribution of Text Lengths in "{text_column}"')
    plt.xlabel('Text Length')
    plt.ylabel('Frequency')
    plt.grid(True)
    plt.show()
else:
    print(f"\nWarning: Text column '{text_column}' not found in dataset. Skipping text length analysis.")

if label_column in df.columns:
    print(f"\n--- Analysis of '{label_column}' column ---")
    print("Class distribution:")
    print(df[label_column].value_counts())
    print("\nClass distribution (percentage):")
    print(df[label_column].value_counts(normalize=True) * 100)

    plt.figure(figsize=(8, 6))
    sns.countplot(x=label_column, data=df)
    plt.title(f'Distribution of Classes in "{label_column}"')
    plt.xlabel('Class')
    plt.ylabel('Count')
    plt.grid(axis='y')
    plt.show()
else:
    print(f"\nWarning: Label column '{label_column}' not found in dataset. Skipping class distribution analysis.")

print("\n--- EDA Complete ---")
print("Next steps: Depending on your dataset, you might want to consider:")
print("1. Data cleaning (removing special characters, HTML tags, etc.)")
print("2. Text preprocessing (tokenization, stemming/lemmatization, stop word removal)")
print("3. Feature engineering (TF-IDF, word embeddings)")
print("4. Advanced visualization")
