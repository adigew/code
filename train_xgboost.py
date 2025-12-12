import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

# Step 1: Import the new data loading class
try:
    from meajor_data_loader import MeajorDataLoader
except ImportError:
    print("Error: 'meajor_data_loader.py' not found.")
    print("Please ensure the data loader script is in the same directory.")
    exit()

def train_xgboost_model():
    """
    Loads data, trains an XGBoost classifier, evaluates it, and saves the model.
    """
    # 2. Load Data using MeajorDataLoader
    print("Loading data for XGBoost training...")
    loader = MeajorDataLoader()
    df = loader.load_data()

    if df is None:
        print("Data loading failed. Exiting XGBoost training.")
        return

    # For the XGBoost model, we'll use a subset of numerical and categorical features.
    # Text-heavy features like 'body', 'subject' are excluded for this model.
    # URL-based features and attachment info are good candidates as per the README.
    
    feature_columns = [
        'url_count', 
        'url_length_max', 
        'url_length_avg', 
        'url_subdom_max', 
        'url_subdom_avg', 
        'attachment_count', 
        'has_attachments'
    ]
    
    # Convert selected feature columns to numeric, coercing errors
    for col in feature_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    # Fill any NaNs that might have been introduced by the coercion
    df[feature_columns] = df[feature_columns].fillna(0)

    # 3. Prepare Data for Training
    print("Preparing data for training...")
    X = df[feature_columns]
    y = df['label']

    # The original script loaded pre-split data. Here we load the full dataframe.
    # We will use the loader's split method if available, or just use train_test_split directly.
    # The loader's split method is a simple wrapper, so using train_test_split is fine.

    # Splitting the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Data split complete. Training set: {len(X_train)} rows, Test set: {len(X_test)} rows.")

    # 4. Train XGBoost Model
    print("Training XGBoost model... This may take a few minutes.")
    # These are some common parameters. For a production system,
    # these would be tuned using GridSearchCV or RandomizedSearchCV.
    xgb_classifier = xgb.XGBClassifier(
        objective='binary:logistic',
        eval_metric='logloss',
        n_estimators=1000,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        early_stopping_rounds=50
        # Enable GPU acceleration if available (optional, requires properly configured environment)
        # tree_method='gpu_hist' 
    )

    # Use early stopping to prevent overfitting and find the optimal number of trees
    xgb_classifier.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )
    print("Model training complete.")

    # 5. Evaluate the Model
    print("Evaluating model performance on the test set...")
    predictions = xgb_classifier.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(y_test, predictions, target_names=['Legitimate (0)', 'Phishing (1)'])

    print(f"\n--- XGBoost Model Evaluation ---")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(report)
    print("---------------------------------")

    # 6. Save the Trained Model
    # We'll use a new directory 'models_v3' for this new thesis plan
    model_dir = 'models_v3'
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        print(f"Created directory: {model_dir}")

    model_path = os.path.join(model_dir, 'xgboost_phishing_detector.joblib')
    joblib.dump(xgb_classifier, model_path)
    print(f"\nModel saved successfully to {model_path}")


if __name__ == "__main__":
    train_xgboost_model()
