"""
==========================================================
SmartEnrollAI
Dataset Builder

Purpose:
Convert intents.json into ML training dataset

Input:
patterns + tags

Output:
X = sentences
y = intent labels

Author:
Himanshu Chavda
==========================================================
"""


import json
import os

from nlp_processor import NLPProcessor



class DatasetBuilder:


    def __init__(self, intent_file):

        self.intent_file = intent_file

        self.processor = NLPProcessor()



    # ---------------------------------------------
    # Load Intent JSON
    # ---------------------------------------------

    def load_intents(self):

        with open(
            self.intent_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data["intents"]



    # ---------------------------------------------
    # Build Dataset
    # ---------------------------------------------


    def build_dataset(self):

        intents = self.load_intents()


        sentences = []

        labels = []


        for intent in intents:


            tag = intent["tag"]


            patterns = intent["patterns"]



            for pattern in patterns:


                processed_text = (
                    self.processor
                    .preprocess(pattern)
                )


                if processed_text:


                    sentences.append(
                        processed_text
                    )


                    labels.append(
                        tag
                    )



        return sentences, labels




# ---------------------------------------------
# Testing
# ---------------------------------------------


if __name__ == "__main__":


    builder = DatasetBuilder(

        "data/intents.json"

    )


    X, y = builder.build_dataset()



    print("\nTotal Sentences:")
    print(len(X))


    print("\nTotal Labels:")
    print(len(y))


    print("\nSample Data\n")


    for i in range(10):

        print(
            X[i],
            " ---> ",
            y[i]
        )