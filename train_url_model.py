import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os

# --- Configuration ---
INPUT_FEATURES_PATH = "meajor_url_features.csv"
MODEL_OUTPUT_DIR = "models"
MODEL_FILENAME = "xgboost_url_model.joblib"
MODEL_PATH = os.path.join(MODEL_OUTPUT_DIR, MODEL_FILENAME)

# Ensure model output directory exists
os.makedirs(MODEL_OUTPUT_DIR, exist_ok=True)

# --- Main Training Logic ---
def main():
    """
    Main function to orchestrate URL model training.
    """
    print(f"Loading URL features from: {INPUT_FEATURES_PATH}")

    try:
        df = pd.read_csv(INPUT_FEATURES_PATH)
        print("URL features loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Input features file not found at {INPUT_FEATURES_PATH}. Please ensure the file exists.")
        return
    except Exception as e:
        print(f"An error occurred during file loading: {e}")
        return

    print(f"Dataset shape: {df.shape}")
    print("First 5 rows of features:")
    print(df.head())

    # Separate features (X) and labels (y)
    X = df.drop('label', axis=1)
    y = df['label']

    # Split data into training and testing sets
    print("\nSplitting data into training and testing sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")
    print(f"X_test shape: {X_test.shape}, y_test shape: {y_test.shape}")

    # Initialize and train XGBoost classifier
    print("\nTraining XGBoost classifier...")
    model = xgb.XGBClassifier(objective='binary:logistic', eval_metric='logloss', use_label_encoder=False, random_state=42)
    model.fit(X_train, y_train)
    print("XGBoost classifier trained.")

    # Evaluate the model
    print("\nEvaluating model performance...")
    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")

    # Save the trained model
    print(f"\nSaving trained XGBoost model to: {MODEL_PATH}")
    try:
        joblib.dump(model, MODEL_PATH)
        print("Model saved successfully.")
    except Exception as e:
        print(f"An error occurred while saving the model: {e}")

    print("\nURL model training script finished.")

if __name__ == "__main__":
    main()
