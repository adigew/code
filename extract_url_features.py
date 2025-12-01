import pandas as pd
import re
import os
from urllib.parse import urlparse

# --- Configuration ---
INPUT_DATA_PATH = "meajor_preprocessed.csv"
OUTPUT_FILENAME = "meajor_url_features.csv"
OUTPUT_DATA_PATH = OUTPUT_FILENAME

# --- Feature Extraction Functions ---
def get_num_urls(urls_str):
    """Counts the number of URLs in a string (assuming URLs are comma-separated)."""
    if pd.isna(urls_str):
        return 0
    return len(urls_str.split(','))

def get_url_length_avg(urls_str):
    """Calculates the average length of URLs."""
    if pd.isna(urls_str):
        return 0.0
    urls = urls_str.split(',')
    lengths = [len(url.strip()) for url in urls if url.strip()]
    return sum(lengths) / len(lengths) if lengths else 0.0

def get_num_subdomains(url):
    """Counts the number of subdomains in a single URL."""
    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname
        if hostname:
            parts = hostname.split('.')
            # Subtract 2 for top-level domain and domain name (e.g., .com, example)
            # This is a heuristic and might need refinement for complex TLDs
            return max(0, len(parts) - 2)
        return 0
    except:
        return 0

def has_suspicious_keywords(url):
    """Checks for suspicious keywords in a URL."""
    if not isinstance(url, str):
        return 0
    suspicious_keywords = ['login', 'signin', 'verify', 'account', 'update', 'secure', 'webscr', 'cmd', 'dispatch']
    for keyword in suspicious_keywords:
        if keyword in url.lower():
            return 1
    return 0

def has_ip_address(url):
    """Checks if a URL contains an IP address instead of a domain name."""
    if not isinstance(url, str):
        return 0
    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname
        if hostname:
            # Simple regex to check for IPv4 or IPv6
            ipv4_pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
            ipv6_pattern = r"^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$"
            if re.match(ipv4_pattern, hostname) or re.match(ipv6_pattern, hostname):
                return 1
        return 0
    except:
        return 0

# --- Main Feature Extraction Logic ---
def main():
    """
    Main function to orchestrate URL feature extraction.
    """
    print(f"Loading dataset from: {INPUT_DATA_PATH}")

    try:
        df = pd.read_csv(INPUT_DATA_PATH, usecols=['urls', 'label'], low_memory=False)
        print("Dataset loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Input file not found at {INPUT_DATA_PATH}. Please ensure the file exists.")
        return
    except Exception as e:
        print(f"An error occurred during file loading: {e}")
        return

    print(f"Original dataset shape: {df.shape}")

    # Drop rows where 'urls' or 'label' are missing for feature extraction
    initial_rows = df.shape[0]
    df.dropna(subset=['urls', 'label'], inplace=True)
    print(f"Dropped {initial_rows - df.shape[0]} rows with missing 'urls' or 'label'. New shape: {df.shape}")

    # Convert label to integer if it's float (from previous EDA it was float64)
    df['label'] = df['label'].astype(int)

    # Apply feature extraction
    print("\nExtracting URL features...")
    df['num_urls'] = df['urls'].apply(get_num_urls)
    df['avg_url_length'] = df['urls'].apply(get_url_length_avg)
    
    # For subdomain and IP address, we need to iterate through individual URLs
    # This might be slow for very large datasets, consider optimization if needed.
    df['num_subdomains_max'] = df['urls'].apply(lambda x: max([get_num_subdomains(u.strip()) for u in x.split(',') if u.strip()] if pd.notna(x) else [0]))
    df['has_suspicious_keyword'] = df['urls'].apply(lambda x: 1 if any(has_suspicious_keywords(u.strip()) for u in x.split(',') if u.strip()) else 0 if pd.notna(x) else 0)
    df['has_ip_address_in_url'] = df['urls'].apply(lambda x: 1 if any(has_ip_address(u.strip()) for u in x.split(',') if u.strip()) else 0 if pd.notna(x) else 0)

    # Select features and label for saving
    features_df = df[['num_urls', 'avg_url_length', 'num_subdomains_max',
                      'has_suspicious_keyword', 'has_ip_address_in_url', 'label']]

    print("\nURL feature extraction complete.")
    print(f"Features DataFrame shape: {features_df.shape}")
    print("First 5 rows of features:")
    print(features_df.head())

    # Save the extracted features
    print(f"\nSaving URL features to: {OUTPUT_DATA_PATH}")
    try:
        features_df.to_csv(OUTPUT_DATA_PATH, index=False)
        print("URL features saved successfully.")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

    print("\nURL feature extraction script finished.")

if __name__ == "__main__":
    main()
