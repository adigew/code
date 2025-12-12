import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

class MeajorDataLoader:
    def __init__(self, file_path='meajor_preprocessed.csv'):
        self.file_path = file_path
        self.data = None

    def load_data(self, target_column='label'):
        """
        Loads the preprocessed meajor dataset from a CSV file.
        """
        try:
            self.data = pd.read_csv(self.file_path, low_memory=False)
            print(f"Data loaded successfully from {self.file_path}. Shape: {self.data.shape}")
            
            # Display info and value counts for 'label' before dropping NaNs
            print("\n--- DataFrame Info Before NaN Handling ---")
            self.data.info()
            print("\n--- 'label' Value Counts Before NaN Handling ---")
            print(self.data['label'].value_counts(dropna=False))

            # Drop rows where 'label' is NaN
            initial_rows = self.data.shape[0]
            self.data.dropna(subset=[target_column], inplace=True)
            rows_dropped = initial_rows - self.data.shape[0]
            if rows_dropped > 0:
                print(f"\nDropped {rows_dropped} rows with NaN values in the '{target_column}' column.")
                print(f"New data shape after dropping NaNs: {self.data.shape}")

            # Display info and value counts for 'label' after dropping NaNs
            print("\n--- DataFrame Info After NaN Handling ---")
            self.data.info()
            print("\n--- 'label' Value Counts After NaN Handling ---")
            print(self.data['label'].value_counts(dropna=False))

            return self.data
        except FileNotFoundError:
            print(f"Error: The file {self.file_path} was not found.")
            return None
        except Exception as e:
            print(f"An error occurred while loading data: {e}")
            return None

    def get_features_target(self, target_column='label'):
        """
        Separates features (X) and target (y) from the loaded data.
        Assumes 'label' is the target column.
        """
        if self.data is None:
            print("Data not loaded. Please call load_data() first.")
            return None, None
        
        if target_column not in self.data.columns:
            print(f"Error: Target column '{target_column}' not found in the dataset.")
            return None, None
        
        X = self.data.drop(columns=[target_column])
        y = self.data[target_column]
        print(f"Features shape: {X.shape}, Target shape: {y.shape}")
        return X, y

    def split_data(self, X, y, test_size=0.2, random_state=42, stratify=True):
        """
        Splits the data into training and testing sets.
        """
        if X is None or y is None:
            print("Features or target not provided for splitting.")
            return None, None, None, None
        
        if stratify:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=y)
        else:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)
        
        print(f"Data split into train ({len(X_train)} samples) and test ({len(X_test)} samples).")
        return X_train, X_test, y_train, y_test

if __name__ == '__main__':
    # Example usage:
    loader = MeajorDataLoader()
    df = loader.load_data(target_column='label')

    if df is not None:
        X, y = loader.get_features_target()
        if X is not None and y is not None:
            X_train, X_test, y_train, y_test = loader.split_data(X, y)
            print("\nExample of first 5 rows of X_train:")
            print(X_train.head())
            print("\nExample of first 5 rows of y_train:")
            print(y_train.head())
    
