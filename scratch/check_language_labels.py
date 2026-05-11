import pandas as pd
df = pd.read_csv('datasets/final/test_mixed.csv')
print("Unique languages:", df['language'].unique())
