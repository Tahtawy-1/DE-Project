# DE-Project

A data engineering project about world countries. We collect data from the [REST Countries](https://restcountries.com) API, clean it, explore it, and show the results in an interactive dashboard. A small model also predicts a country's region from its location.

## Run the dashboard

Install the packages:

```
pip install pandas numpy requests matplotlib seaborn scikit-learn nltk plotly streamlit
```

Then, from the main project folder:

```
python -m streamlit run Project/Dashboard/Dashboard.py
```

## What's inside

| Path | What it does |
|---|---|
| `Project/main.py` | Gets the data from the API and cleans it |
| `Project/main.ipynb` | Our first exploration of the data |
| `Project/exploratory_visualizations/` | One script per chart or analysis |
| `Project/Feature engineering/` | Adds new columns, such as time zone and climate zone, and compares two countries |
| `Project/ML/ML.py` | Trains and tests the model |
| `Project/Dashboard/Dashboard.py` | The dashboard |

Run every script from the main project folder, for example `python Project/ML/ML.py`.

## Rebuild the data (optional)

The data files are already included. To make them again:

1. Run `python Project/main.py` (needs a REST Countries API key).
2. Run `python "Project/Feature engineering/New Features.py"`.
3. Copy `Feature_Engineered.csv` into the `Project` folder, where the dashboard reads it.

## The model

A Naive Bayes classifier that predicts a country's region from its latitude and longitude. It gets 95% right on the 20 test countries, compared with 30% for always guessing the biggest region. Over 200 random splits it averages about 92%.

## Limitations

- The data covers 100 countries.
- Region labels come from the API and are not neutral facts. See the data ethics section in the dashboard.
