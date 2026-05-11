import pandas as pd

for split in ['train', 'val', 'test_mixed']:
    df = pd.read_csv(f'datasets/final/{split}.csv')
    tr_count = len(df[df['language'] == 'turkish'])
    total = len(df)
    print(f"{split.upper()}: Total={total}, Turkish={tr_count}")
