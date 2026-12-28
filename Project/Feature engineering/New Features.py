import pandas as pd

df = pd.read_csv("Cleaned_Data.csv")

# TimeZone
offset = (df["Longitude"] / 15).round().astype(int).astype(str)
df["TimeZone"] = "UTC" + " " + offset

print(df[["TimeZone", "Name", "Longitude"]].head())

# Population Category
print("-"*50)

df['Population category'] = 'Small'

df.loc[df['Population'] >= 10000000, 'Population category'] = 'Medium'

df.loc[df['Population'] >= 50000000, 'Population category'] = 'Large'

df.loc[df['Population'] >= 100000000, 'Population category'] = 'Very Large'

print(df[['Population', "Name", 'Population category']].head())

# every region poplation
print("-"*50)

Grouped_data = df.groupby('Region').aggregate({"Population" : "sum"})

# New Feature: the percentage a countries population is from the regions population?

df["Population Percentage"] = df["Population"] / df["Region"].map(Grouped_data["Population"]) * 100

print(df[["Population Percentage", "Name"]].head())

# distance from the equator and a climate zone based on it
# Simplified zones, in degrees of latitude:
# 0-23.5 Tropical, 23.5-35 Subtropical, 35-55 Temperate, 55-90 Cold
print("-"*50)

df['Climate Zone'] = pd.cut(
    df['Latitude'].abs(),
    bins=[0, 23.5, 35, 55, 90],
    labels=['Tropical', 'Subtropical', 'Temperate', 'Cold'],
    include_lowest=True,
)

print(df[["Climate Zone","Latitude", "Name"]].head())

df.to_csv("Feature_Engineered.csv")