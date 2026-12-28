import pandas as pd

df = pd.read_csv("Feature_Engineered.csv")

# every region poplation
Grouped_data = df.groupby('Region').aggregate({"Population" : "sum"})

print(Grouped_data.head())

# New Feature: the percentage a countries population is from the regions population?

df["Population Percentage"] = df["Population"] / df["Region"].map(Grouped_data["Population"]) * 100

print(df["Population Percentage"].head())