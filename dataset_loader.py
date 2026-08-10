"""
==========================================================
SmartEnrollAI - Dataset Loader
----------------------------------------------------------

Module:
    dataset_loader.py

Purpose:
    Load and process chatbot intent dataset.

Responsibilities:
    ✔ Load intents.json
    ✔ Validate JSON structure
    ✔ Extract training patterns
    ✔ Extract intent tags
    ✔ Extract responses
    ✔ Extract entities
    ✔ Prepare dataset for ML training

Author:
    Himanshu Chavda

Project:
    AI Registration Assistant
==========================================================
"""


import json
import os
from typing import Dict, List, Tuple


class DatasetLoader:
    """
    Handles loading and processing chatbot dataset.
    """


    def __init__(self, file_path: str):

        self.file_path = file_path

        self.intents = []



    # -----------------------------------------------------
    # Load JSON File
    # -----------------------------------------------------

    def load_json(self) -> Dict:
        """
        Load intents.json file.

        Returns:
            dict
        """

        if not os.path.exists(self.file_path):

            raise FileNotFoundError(
                f"Dataset file not found: {self.file_path}"
            )


        try:

            with open(
                self.file_path,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)


            return data


        except json.JSONDecodeError:

            raise ValueError(
                "Invalid JSON format in intents file"
            )



    # -----------------------------------------------------
    # Validate JSON Structure
    # -----------------------------------------------------

    def validate_dataset(self, data: Dict) -> bool:
        """
        Validate intents.json structure.

        Required:

        {
            "intents":[]
        }

        """

        if "intents" not in data:

            raise KeyError(
                "Missing 'intents' key in dataset"
            )


        if not isinstance(data["intents"], list):

            raise TypeError(
                "'intents' must be a list"
            )


        for intent in data["intents"]:


            required_fields = [

                "tag",
                "patterns",
                "responses"

            ]


            for field in required_fields:


                if field not in intent:

                    raise KeyError(
                        f"Missing field '{field}' "
                        f"in intent {intent}"
                    )


        return True



    # -----------------------------------------------------
    # Extract Training Data
    # -----------------------------------------------------

    def extract_training_data(
            self
    ) -> Tuple[List[str], List[str]]:
        """
        Extract patterns and labels.

        Returns:

            patterns:
                User sentences

            tags:
                Intent labels

        Example:

        patterns:

        [
          "hello",
          "register me"
        ]


        tags:

        [
          "greeting",
          "registration"
        ]

        """


        data = self.load_json()


        self.validate_dataset(data)


        patterns = []

        tags = []



        for intent in data["intents"]:


            tag = intent["tag"]


            for pattern in intent["patterns"]:


                patterns.append(pattern)

                tags.append(tag)



        return patterns, tags



    # -----------------------------------------------------
    # Extract Responses
    # -----------------------------------------------------

    def extract_responses(
            self
    ) -> Dict[str, List[str]]:
        """
        Extract chatbot responses.

        Returns:

        {
          greeting:[
             "Hello"
          ]
        }

        """


        data = self.load_json()


        responses = {}



        for intent in data["intents"]:


            responses[intent["tag"]] = (
                intent.get(
                    "responses",
                    []
                )
            )


        return responses



    # -----------------------------------------------------
    # Extract Entities
    # -----------------------------------------------------

    def extract_entities(
            self
    ) -> Dict[str, List[str]]:
        """
        Extract required entities
        from intents.

        Example:

        registration:

        [
          full_name,
          email,
          phone
        ]

        """


        data = self.load_json()


        entities = {}



        for intent in data["intents"]:


            tag = intent["tag"]


            entities[tag] = (
                intent.get(
                    "required_entities",
                    []
                )
            )


        return entities



    # -----------------------------------------------------
    # Extract Complete Dataset
    # -----------------------------------------------------

    def get_dataset(self) -> Dict:
        """
        Return complete processed dataset.

        """

        data = self.load_json()


        self.validate_dataset(data)



        patterns, tags = (
            self.extract_training_data()
        )


        responses = (
            self.extract_responses()
        )


        entities = (
            self.extract_entities()
        )


        return {

            "patterns": patterns,

            "tags": tags,

            "responses": responses,

            "entities": entities

        }



# ==========================================================
# Testing
# ==========================================================


if __name__ == "__main__":


    loader = DatasetLoader(
        "data/intents.json"
    )


    dataset = loader.get_dataset()



    print("\n============================")
    print("Dataset Loaded Successfully")
    print("============================")


    print(
        "\nTotal Training Sentences:",
        len(dataset["patterns"])
    )


    print(
        "Total Intent Classes:",
        len(set(dataset["tags"]))
    )



    print(
        "\nFirst 5 Patterns:"
    )

    for item in dataset["patterns"][:5]:

        print("-", item)



    print(
        "\nFirst 5 Labels:"
    )

    for item in dataset["tags"][:5]:

        print("-", item)