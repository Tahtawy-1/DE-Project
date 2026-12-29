import pandas as pd
import nltk
from nltk.classify.scikitlearn import SklearnClassifier
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

DataSet = pd.read_csv("Cleaned_Data.csv")

DataSet = DataSet.dropna(
    subset=["Latitude", "Longitude", "Region"]
)

features = []

for index, row in DataSet.iterrows():
    feature = {
        "latitude": row["Latitude"],
        "longitude": row["Longitude"]
    }

    features.append((feature, row["Region"]))

labels = DataSet["Region"].tolist()

train_set, test_set = train_test_split(
    features,
    test_size=0.2,
    random_state=42,
    stratify=labels
)

# GaussianNB = Naive Bayes for numbers. NLTK's own version treats each number as a separate word
classifier = SklearnClassifier(GaussianNB(), sparse=False).train(train_set)

accuracy = nltk.classify.accuracy(classifier, test_set)

print("Accuracy:")
print(accuracy)

print("\nPredictions:")

for feature, actual in test_set:
    prediction = classifier.classify(feature)
    print("Actual:", actual, "| Predicted:", prediction)