"""
====================================================
SmartEnrollAI
Model Testing Module

Purpose:
Test trained intent classification model

Input
 |
 NLP Processing
 |
 TF-IDF Vectorization
 |
 Intent Prediction
 |
 Confidence Score

Author:
Himanshu Chavda
====================================================
"""


# ====================================================
# Imports
# ====================================================

import os
import joblib


from nlp_processor import NLPProcessor



# ====================================================
# Model Paths
# ====================================================


MODEL_PATH = "models/model.pkl"

VECTORIZER_PATH = "models/vectorizer.pkl"

LABEL_ENCODER_PATH = "models/label_encoder.pkl"



# ====================================================
# Load ML Artifacts
# ====================================================


print("\nLoading Model Files...")


model = joblib.load(
    MODEL_PATH
)


vectorizer = joblib.load(
    VECTORIZER_PATH
)


label_encoder = joblib.load(
    LABEL_ENCODER_PATH
)



print("✔ Model Loaded")

print("✔ Vectorizer Loaded")

print("✔ Label Encoder Loaded")



# ====================================================
# NLP Processor
# ====================================================


processor = NLPProcessor()



# ====================================================
# Prediction Function
# ====================================================


def predict_intent(user_input):


    # ------------------------------
    # Text Preprocessing
    # ------------------------------

    cleaned_text = processor.preprocess(
        user_input
    )


    # ------------------------------
    # Convert Text into TF-IDF
    # ------------------------------

    vectorized_text = vectorizer.transform(
        [
            cleaned_text
        ]
    )


    # ------------------------------
    # Predict Intent
    # ------------------------------

    prediction = model.predict(
        vectorized_text
    )


    # Convert number to intent name

    intent = label_encoder.inverse_transform(
        prediction
    )[0]



    # ------------------------------
    # Confidence Score
    # ------------------------------

    probabilities = model.predict_proba(
        vectorized_text
    )


    confidence = max(
        probabilities[0]
    )



    confidence_percentage = round(
        confidence * 100,
        2
    )



    return intent, confidence_percentage




# ====================================================
# Testing Examples
# ====================================================


test_inputs = [

    "Register me",

    "I want to apply for internship",

    "Tell me internship details",

    "How can I get certificate?",

    "I forgot my password",

    "Who can apply for this internship?"

]



print("\n")
print("="*50)

print("SMARTENROLLAI MODEL TESTING")

print("="*50)



for text in test_inputs:


    intent, confidence = predict_intent(
        text
    )


    print("\nInput:")

    print(text)


    print("\nIntent:")

    print(intent)


    print("\nConfidence:")

    print(
        str(confidence) + "%"
    )


    print("-"*50)