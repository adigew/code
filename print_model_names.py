import pandas as pd
df = pd.read_excel("models.xlsx")
print(df["Model Name"].tolist())
