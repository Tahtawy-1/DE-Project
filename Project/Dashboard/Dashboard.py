from ast import literal_eval
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from nltk.classify.scikitlearn import SklearnClassifier
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

st.set_page_config(page_title="Countries dashboard", layout="wide")
st.title("Countries dashboard")

DATA = Path(__file__).resolve().parent.parent / "Feature_Engineered.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA)
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    df["Currency"] = df["Currency"].fillna("None")
    return df

df = load_data()
REGIONS = sorted(df["Region"].unique())
COLORS = dict(zip(REGIONS, px.colors.qualitative.Safe))

# Filters
st.sidebar.header("Filters")
picked_regions = st.sidebar.multiselect("Region", REGIONS)
search = st.sidebar.text_input("Country name contains")

view = df
if picked_regions:
    view = view[view["Region"].isin(picked_regions)]
if search:
    view = view[view["Name"].str.contains(search, case=False, regex=False)]
if view.empty:
    st.warning("No countries match these filters.")
    st.stop()
    
# Map & Table
st.header(f"Map and table ({len(view)} countries)")
fig = px.scatter_geo(view, lat="Latitude", lon="Longitude", color="Region",
                     color_discrete_map=COLORS, size="Population", size_max=40,
                     hover_name="Name", hover_data=["Language", "Currency", "Climate Zone"])
fig.update_traces(marker_sizemin=4)
st.plotly_chart(fig)
st.dataframe(view.drop(columns=["Economy"]), hide_index=True)

# Interactive charts
st.header("Charts")

# Chart 1: largest populations
n = st.slider("How many countries?", 5, 20, 10)
top = view.nlargest(n, "Population").sort_values("Population")
st.plotly_chart(px.bar(top, x="Population", y="Name", orientation="h",
                       title="Largest populations"))

# Chart 2: climate zones in each region
zones = view.groupby(["Region", "Climate Zone"]).size().reset_index(name="Countries")
st.plotly_chart(px.bar(zones, x="Region", y="Countries", color="Climate Zone",
                       category_orders={"Climate Zone": ["Tropical", "Subtropical", "Temperate", "Cold"]},
                       title="Climate zones by region"))

# Chart 3: inequality over time
@st.cache_data
def gini_table(df):
    rows = [(name, int(year), value)
            for name, text in zip(df["Name"], df["Economy"])
            for year, value in literal_eval(text)["gini_coefficient"].items()]
    return pd.DataFrame(rows, columns=["Country", "Year", "Gini"]).sort_values(["Country", "Year"])

gini = gini_table(df)
compare = st.multiselect("Countries to compare", sorted(gini["Country"].unique()),
                         default=["Brazil", "China", "Germany"])
st.plotly_chart(px.line(gini[gini["Country"].isin(compare)], x="Year", y="Gini",
                        color="Country", markers=True, title="Income inequality (Gini)"))

# Chart 4: total population by region
left, right = st.columns(2)
region_totals = view.groupby("Region", as_index=False)["Population"].sum().sort_values("Population")
left.plotly_chart(px.bar(region_totals, x="Population", y="Region", orientation="h",
                         title="Total population by region"))

# Chart 5: area vs inequality (GDP is missing from our data, so this uses each country's latest Gini)
latest_gini = gini.drop_duplicates("Country", keep="last")
area_gini = view.merge(latest_gini, left_on="Name", right_on="Country")
if area_gini.empty:
    right.info("None of these countries have Gini data.")
else:
    right.plotly_chart(px.scatter(area_gini, x="Area", y="Gini", log_x=True,
                                  hover_name="Name", hover_data=["Region", "Year"],
                                  labels={"Area": "Area (km², log scale)", "Gini": "Latest Gini"},
                                  title="Country area vs income inequality"))

# Chart 6: top 10 currencies, with the rest grouped as "Other"
left, right = st.columns(2)
counts = view["Currency"].value_counts()
currencies = counts.head(10)
if len(counts) > 10:
    currencies["Other"] = counts.iloc[10:].sum()
currencies = currencies[::-1].rename_axis("Currency").reset_index(name="Countries")
left.plotly_chart(px.bar(currencies, x="Countries", y="Currency", orientation="h",
                         title="Most used currencies"))

# Chart 7: languages shared by more than one country
languages = view["Language"].value_counts()
languages = languages[languages > 1][::-1].rename_axis("Language").reset_index(name="Countries")
if languages.empty:
    right.info("None of these countries share a language.")
else:
    right.plotly_chart(px.bar(languages, x="Countries", y="Language", orientation="h",
                              title="Languages shared by more than one country"))
    right.caption("Counts only the first language listed for each country.")

# Chart 8: population and area outliers
measure = st.selectbox("Show outliers for", ["Population", "Area"])
st.plotly_chart(px.box(view, x=measure, hover_name="Name",
                       labels={"Area": "Area (km²)"}, title=f"{measure} outliers"))

# Model
st.header("Model: predicting a country's region")

def to_features(lat, lon):
    return {"latitude": lat, "longitude": lon}

@st.cache_resource
def train_model(df):
    train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["Region"])
    model = SklearnClassifier(GaussianNB(), sparse=False).train(
        [(to_features(lat, lon), region)
         for lat, lon, region in zip(train["Latitude"], train["Longitude"], train["Region"])])
    test = test.copy()
    test["Predicted"] = [model.classify(to_features(lat, lon))
                         for lat, lon in zip(test["Latitude"], test["Longitude"])]
    return model, test

model, test = train_model(df)

left, right = st.columns(2)
left.metric("Accuracy on test countries", f"{(test['Region'] == test['Predicted']).mean():.0%}")
right.metric("Always guessing the biggest region", f"{(test['Region'] == df['Region'].mode()[0]).mean():.0%}")

matrix = pd.crosstab(test["Region"], test["Predicted"])
matrix = matrix.reindex(index=REGIONS, columns=REGIONS, fill_value=0)
st.plotly_chart(px.imshow(matrix, text_auto=True, color_continuous_scale="Blues",
                          labels={"x": "Predicted region", "y": "Actual region", "color": "Countries"},
                          title="Actual vs predicted region"))

st.subheader("Try it yourself")
lat = st.slider("Latitude", -90.0, 90.0, 31.5)
lon = st.slider("Longitude", -180.0, 180.0, 35.5)
result = model.prob_classify(to_features(lat, lon))
chances = pd.DataFrame({"Region": REGIONS, "Probability": [result.prob(r) for r in REGIONS]})
st.plotly_chart(px.bar(chances, x="Region", y="Probability", range_y=[0, 1],
                       title=f"Predicted region: {result.max()}"))

st.header("Data ethics")
st.markdown(
    """The data provided by the API (REST API) presents political judgements as if they were neutral facts. for instance, it lists Abkhazia as a separate entry alongside other countries, although only little countries recognize it and most of the world consider it part of Georgia.

The REST countries API official documentation says they leave the political stances part to its users. However, its structure includes choices, the API provides a “disputed” field, our team decided NOT to take it, standing away from political stances where our work may get questioned, and as researchers, we only took the fields that actually serve valuable information (Documented in the code explanation file)."""
    )
st.caption("Data: [REST Countries](https://restcountries.com)")