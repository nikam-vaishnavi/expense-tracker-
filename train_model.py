import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle
import os

os.makedirs("model", exist_ok=True)

data = pd.read_csv("Personal_Finance_Dataset.csv")
data = data[data["Type"] == "Expense"]

X = data["Transaction Description"]
y = data["Category"]

vectorizer = TfidfVectorizer()
X_vec = vectorizer.fit_transform(X)

model = LogisticRegression(max_iter=1000)
model.fit(X_vec, y)

pickle.dump(model, open("model/model.pkl", "wb"))
pickle.dump(vectorizer, open("model/vectorizer.pkl", "wb"))

print("Model ready!")
