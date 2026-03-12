import pandas as pd
try:
    df = pd.read_excel("models.xlsx")
    print(df.to_string())
except Exception as e:
    print(f"Error reading Excel: {e}")
