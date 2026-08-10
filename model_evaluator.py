"""
====================================================
SmartEnrollAI
Model Evaluation Module

Purpose:
Evaluate trained NLP Intent Classification Model

Metrics:

✔ Accuracy
✔ Precision
✔ Recall
✔ F1 Score
✔ Classification Report
✔ Confusion Matrix


Author:
Himanshu Chavda
====================================================
"""


# ====================================================
# Imports
# ====================================================

import os
import joblib

import matplotlib.pyplot as plt


from sklearn.metrics import (

    accuracy_score,

    precision_score,

    recall_score,

    f1_score,

    classification_report,

    confusion_matrix

)



from dataset_builder import DatasetBuilder

from nlp_processor import NLPProcessor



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



REPORT_PATH = os.path.join(

    MODEL_FOLDER,

    "evaluation_report.txt"

)



CM_PATH = os.path.join(

    MODEL_FOLDER,

    "confusion_matrix.png"

)



# ====================================================
# Load Model Components
# ====================================================


print("\nLoading trained model...")


model = joblib.load(

    MODEL_PATH

)


vectorizer = joblib.load(

    VECTORIZER_PATH

)


label_encoder = joblib.load(

    LABEL_ENCODER_PATH

)



print("Model Loaded Successfully")



# ====================================================
# Load Dataset
# ====================================================


print("\nLoading Dataset...")


builder = DatasetBuilder()


texts, labels = builder.build_dataset()



print(

"Total Samples:",

len(texts)

)



# ====================================================
# NLP Processing
# ====================================================


processor = NLPProcessor()


processed_texts = []


for text in texts:


    processed_texts.append(

        processor.preprocess(text)

    )



# ====================================================
# Transform Text
# ====================================================


X = vectorizer.transform(

    processed_texts

)



y_true = label_encoder.transform(

    labels

)



# ====================================================
# Prediction
# ====================================================


print("\nGenerating Predictions...")


y_pred = model.predict(

    X

)



# ====================================================
# Evaluation Metrics
# ====================================================


accuracy = accuracy_score(

    y_true,

    y_pred

)



precision = precision_score(

    y_true,

    y_pred,

    average="weighted"

)



recall = recall_score(

    y_true,

    y_pred,

    average="weighted"

)



f1 = f1_score(

    y_true,

    y_pred,

    average="weighted"

)



# ====================================================
# Display Results
# ====================================================


print("\n===================================")

print("SMART ENROLL AI MODEL EVALUATION")

print("===================================")


print(

f"""

Accuracy  : {accuracy*100:.2f} %

Precision : {precision*100:.2f} %

Recall    : {recall*100:.2f} %

F1 Score  : {f1*100:.2f} %

"""

)



# ====================================================
# Classification Report
# ====================================================


report = classification_report(

    y_true,

    y_pred,

    target_names=label_encoder.classes_

)



print("\nClassification Report")

print(report)



# ====================================================
# Save Evaluation Report
# ====================================================


with open(

    REPORT_PATH,

    "w",

    encoding="utf-8"

) as file:


    file.write(

        "SmartEnrollAI Model Evaluation\n"

    )


    file.write(

        "==============================\n\n"

    )


    file.write(

        f"Accuracy : {accuracy*100:.2f}%\n"

    )


    file.write(

        f"Precision : {precision*100:.2f}%\n"

    )


    file.write(

        f"Recall : {recall*100:.2f}%\n"

    )


    file.write(

        f"F1 Score : {f1*100:.2f}%\n\n"

    )


    file.write(

        report

    )



print(

"\nEvaluation report saved:",

REPORT_PATH

)



# ====================================================
# Confusion Matrix
# ====================================================


cm = confusion_matrix(

    y_true,

    y_pred

)



plt.figure(

    figsize=(12,10)

)


plt.imshow(cm)


plt.title(

    "SmartEnrollAI Intent Classification Confusion Matrix"

)


plt.xlabel(

    "Predicted Intent"

)


plt.ylabel(

    "Actual Intent"

)



plt.colorbar()



plt.savefig(

    CM_PATH,

    bbox_inches="tight"

)


plt.close()



print(

"Confusion Matrix Saved:",

CM_PATH

)



print("\n===================================")

print("Evaluation Completed Successfully")

print("===================================")