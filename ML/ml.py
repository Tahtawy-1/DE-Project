
import pandas as pd
import nltk
from sklearn.model_selection import train_test_split

DataSet = pd.read_csv("Cleaned_Data.csv")

DataSet = DataSet.dropna(
    subset=["Latitude", "Longitude", "Region"]
)

features = []

for index, row in DataSet.iterrows():
    feature = {
        "latitude": str(row["Latitude"]),
        "longitude": str(row["Longitude"])
    }

    features.append((feature, row["Region"]))

labels = DataSet["Region"].tolist()

train_set, test_set = train_test_split(
    features,
    test_size=0.2,
    random_state=42,
    stratify=labels
)

classifier = nltk.NaiveBayesClassifier.train(train_set)

accuracy = nltk.classify.accuracy(classifier, test_set)

print("Accuracy:")
print(accuracy)

print("\nPredictions:")

for feature, actual in test_set:
    prediction = classifier.classify(feature)
    print("Actual:", actual, "| Predicted:", prediction)
