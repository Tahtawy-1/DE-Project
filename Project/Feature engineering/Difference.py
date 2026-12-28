import pandas as pd

df = pd.read_csv("Feature_Engineered.csv")

country1 = input("Enter the first country: ").capitalize().strip()
country2 = input("Enter the second country: ").capitalize().strip()

try:
    country1_data = df[df["Name"] == country1][["Currency", "Area", "Language", "Region", "Population", "TimeZone"]].iloc[0]
    country2_data = df[df["Name"] == country2][["Currency", "Area", "Language", "Region", "Population", "TimeZone"]].iloc[0]

    # Calculations:

    # 1. Calculate nominal attributes
    # 1.1. Currency
    d_currency = 0 if country1_data["Currency"] == country2_data["Currency"] else 1

    # 1.2. Language
    d_language = 0 if country1_data["Language"] == country2_data["Language"] else 1
        
    # 1.3. Region
    d_region = 0 if country1_data["Region"] == country2_data["Region"] else 1

    # 1.4. TimeZone
    d_timezone = 0 if country1_data["TimeZone"] == country2_data["TimeZone"] else 1

    # 2. Calulate numerical attributes

    # 2.1. Area
    max_area = df.Area.max()
    min_area = df.Area.min()
    d_area = abs(country1_data["Area"] - country2_data["Area"]) / (max_area - min_area)

    # 2.1. Population
    max_Population = df.Population.max()
    min_Population = df.Population.min()
    d_Population = abs(country1_data["Population"] - country2_data["Population"]) / (max_Population - min_Population)

    # 3. All difference
    d_1_2 = (d_area + d_currency + d_language + d_Population + d_region + d_timezone) / 6

    print(d_1_2)

except KeyError, IndexError:
    print(f"One of the two countries atleast isn't in the database!")