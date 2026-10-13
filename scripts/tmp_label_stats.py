import pandas as pd
path = r'C:\Users\MAHESH G\.cache\kagglehub\datasets\dasgroup\rba-dataset\versions\1\rba-dataset.csv'
df = pd.read_csv(path, usecols=['Is Attack IP','Is Account Takeover'], nrows=100000)
print(df['Is Attack IP'].value_counts(dropna=False).to_dict())
print(df['Is Account Takeover'].value_counts(dropna=False).to_dict())
print((df['Is Attack IP'] | df['Is Account Takeover']).value_counts(dropna=False).to_dict())
