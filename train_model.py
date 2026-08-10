"""
====================================================
SmartEnrollAI
Intent Classification Training Module

Purpose:
Train ML model for chatbot intent prediction

Pipeline:

Intent Dataset
        |
        |
NLP Preprocessing
        |
        |
TF-IDF Vectorization
        |
        |
Label Encoding
        |
        |
Logistic Regression
        |
        |
Evaluation
        |
        |
Save:
        model.pkl
        vectorizer.pkl
        label_encoder.pkl

Author:
Himanshu Chavda
====================================================
"""


# ====================================================
# Imports
# ====================================================

import os
import joblib


from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.linear_model import LogisticRegression

from sklearn.preprocessing import LabelEncoder

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


from nlp_processor import NLPProcessor

from dataset_builder import DatasetBuilder



# ====================================================
# Paths
# ====================================================


MODEL_FOLDER = "models"


MODEL_PATH = os.path.join(
    MODEL_FOLDER,
    "model.pkl"
)


VECTORIZER_PATH = os.path.join(
    MODEL_FOLDER,
    "vectorizer.pkl"
)


LABEL_ENCODER_PATH = os.path.join(
    MODEL_FOLDER,
    "label_encoder.pkl"
)



# Create Model Directory

os.makedirs(
    MODEL_FOLDER,
    exist_ok=True
)



# ====================================================
# Load Dataset
# ====================================================


print("\nLoading Intent Dataset...")


builder = DatasetBuilder(
    "data/intents.json"
)

texts, labels = builder.build_dataset()



print("\nDataset Information")

print("--------------------------")

print(
    "Total Samples:",
    len(texts)
)


print(
    "Total Intents:",
    len(set(labels))
)



# ====================================================
# NLP Processing
# ====================================================


print("\nApplying NLP Preprocessing...")


processor = NLPProcessor()


processed_texts = []


for text in texts:

    cleaned_text = processor.preprocess(text)

    processed_texts.append(
        cleaned_text
    )



# ====================================================
# Label Encoding
# ====================================================


print("\nEncoding Labels...")


label_encoder = LabelEncoder()


encoded_labels = label_encoder.fit_transform(
    labels
)



print(
    "Classes:"
)


print(
    list(label_encoder.classes_)
)



# ====================================================
# TF-IDF Vectorization
# ====================================================


print("\nApplying TF-IDF...")


vectorizer = TfidfVectorizer(
    lowercase=True,
    max_features=10000,
    ngram_range=(1, 3),
    min_df=1,
    max_df=0.90,
    sublinear_tf=True
)

X = vectorizer.fit_transform(

    processed_texts

)


y = encoded_labels



print(

"Feature Matrix Shape:",

X.shape

)



# ====================================================
# Train Test Split
# ====================================================


print("\nSplitting Dataset...")


X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.20,

    random_state=42,

    stratify=y

)



# ====================================================
# Model Training
# ====================================================


print("\nTraining Logistic Regression Model...")


model = LogisticRegression(
    max_iter=3000,
    C=10,
    class_weight="balanced",
    random_state=42
)



model.fit(

    X_train,

    y_train

)



print(
    "Training Completed"
)



# ====================================================
# Evaluation
# ====================================================


print("\nEvaluating Model...")


y_pred = model.predict(

    X_test

)



accuracy = accuracy_score(

    y_test,

    y_pred

)



print("\n==============================")

print(

"Model Accuracy:",

round(

accuracy * 100,

2

),

"%"

)


print("==============================")



print("\nClassification Report")


print(

classification_report(

    y_test,

    y_pred,

    target_names=label_encoder.classes_

)

)



print("\nConfusion Matrix")


print(

confusion_matrix(

    y_test,

    y_pred

)

)



# ====================================================
# Save Artifacts
# ====================================================


print("\nSaving ML Artifacts...")



# Save Model

joblib.dump(

    model,

    MODEL_PATH

)



# Save TF-IDF Vectorizer

joblib.dump(

    vectorizer,

    VECTORIZER_PATH

)



# Save Label Encoder

joblib.dump(

    label_encoder,

    LABEL_ENCODER_PATH

)



print("\n===================================")

print("Training Completed Successfully")

print("===================================")



print(

"\nSaved Files:"

)


print(

"✔ Model:",

MODEL_PATH

)

print(

"✔ Vectorizer:",

VECTORIZER_PATH

)

print(

"✔ Label Encoder:",

LABEL_ENCODER_PATH

)