"""
===============================================================================
SmartEnrollAI
Intent Classification Module
===============================================================================

Responsible for:

1. Loading trained ML model
2. Loading TF-IDF vectorizer
3. Loading label encoder
4. Predicting user intent
5. Returning confidence score

Used by:
    chatbot.py

Expected model files:

    models/model.pkl
    models/vectorizer.pkl
    models/label_encoder.pkl
===============================================================================
"""

import os
import joblib


class IntentClassifier:

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(self):

        self.model = None
        self.vectorizer = None
        self.label_encoder = None

        self.load_model()


    # =========================================================================
    # LOAD MODEL
    # =========================================================================

    def load_model(self):

        try:

            # -----------------------------------------------------------------
            # Get project directory
            # -----------------------------------------------------------------

            base_dir = os.path.dirname(
                os.path.abspath(__file__)
            )

            models_dir = os.path.join(
                base_dir,
                "models"
            )


            # -----------------------------------------------------------------
            # Model paths
            # -----------------------------------------------------------------

            model_path = os.path.join(
                models_dir,
                "model.pkl"
            )

            vectorizer_path = os.path.join(
                models_dir,
                "vectorizer.pkl"
            )

            label_encoder_path = os.path.join(
                models_dir,
                "label_encoder.pkl"
            )


            # -----------------------------------------------------------------
            # Check files
            # -----------------------------------------------------------------

            if not os.path.exists(model_path):

                raise FileNotFoundError(
                    f"Model file not found: {model_path}"
                )


            if not os.path.exists(vectorizer_path):

                raise FileNotFoundError(
                    f"Vectorizer file not found: {vectorizer_path}"
                )


            if not os.path.exists(label_encoder_path):

                raise FileNotFoundError(
                    f"Label encoder file not found: {label_encoder_path}"
                )


            # -----------------------------------------------------------------
            # Load trained objects
            # -----------------------------------------------------------------

            self.model = joblib.load(
                model_path
            )

            self.vectorizer = joblib.load(
                vectorizer_path
            )

            self.label_encoder = joblib.load(
                label_encoder_path
            )


            print(
                "✅ Intent model loaded successfully."
            )


        except FileNotFoundError as error:

            print(
                f"❌ {error}"
            )

            print(
                "Please run train_model.py first."
            )


        except Exception as error:

            print(
                f"❌ Error loading intent model: {error}"
            )


    # =========================================================================
    # PREDICT
    #
    # This method is IMPORTANT.
    #
    # chatbot.py uses:
    #
    #     intent, confidence = classifier.predict(text)
    #
    # Therefore this method must return:
    #
    #     intent
    #     confidence
    # =========================================================================

    def predict(self, text):

        # ---------------------------------------------------------------------
        # Check model
        # ---------------------------------------------------------------------

        if (
            self.model is None
            or self.vectorizer is None
            or self.label_encoder is None
        ):

            return (
                "unknown",
                0.0
            )


        # ---------------------------------------------------------------------
        # Validate text
        # ---------------------------------------------------------------------

        if not isinstance(
            text,
            str
        ):

            return (
                "unknown",
                0.0
            )


        text = text.strip()


        if not text:

            return (
                "unknown",
                0.0
            )


        try:

            # -----------------------------------------------------------------
            # Convert text into TF-IDF vector
            # -----------------------------------------------------------------

            text_vector = (
                self.vectorizer.transform(
                    [text]
                )
            )


            # -----------------------------------------------------------------
            # Predict intent
            # -----------------------------------------------------------------

            prediction = (
                self.model.predict(
                    text_vector
                )
            )


            # -----------------------------------------------------------------
            # Convert encoded label back to intent name
            # -----------------------------------------------------------------

            intent = (
                self.label_encoder.inverse_transform(
                    prediction
                )[0]
            )


            # -----------------------------------------------------------------
            # Calculate confidence
            #
            # IMPORTANT:
            #
            # Return value must be between 0 and 1.
            #
            # Example:
            #
            # 98% → 0.98
            # -----------------------------------------------------------------

            confidence = 0.0


            if hasattr(
                self.model,
                "predict_proba"
            ):

                probabilities = (
                    self.model.predict_proba(
                        text_vector
                    )
                )


                confidence = float(
                    max(
                        probabilities[0]
                    )
                )


            # -----------------------------------------------------------------
            # Keep confidence between 0 and 1
            # -----------------------------------------------------------------

            confidence = max(
                0.0,
                min(
                    confidence,
                    1.0
                )
            )


            return (
                str(intent),
                confidence
            )


        except Exception as error:

            print(
                f"❌ Intent prediction error: {error}"
            )


            return (
                "unknown",
                0.0
            )


    # =========================================================================
    # BACKWARD-COMPATIBLE METHOD
    #
    # If another file uses:
    #
    #     predict_intent(text)
    #
    # it will still work.
    # =========================================================================

    def predict_intent(self, text):

        intent, confidence = (
            self.predict(text)
        )


        return {

            "intent": intent,

            "confidence": round(
                confidence * 100,
                2
            )

        }


# =============================================================================
# TESTING
# =============================================================================

if __name__ == "__main__":

    classifier = IntentClassifier()


    while True:

        user_input = input(
            "\nYou: "
        )


        if user_input.lower() == "exit":

            print(
                "Goodbye!"
            )

            break


        intent, confidence = (
            classifier.predict(
                user_input
            )
        )


        print(
            "\nPrediction:"
        )

        print(
            "Intent:",
            intent
        )

        print(
            "Confidence:",
            round(
                confidence * 100,
                2
            ),
            "%"
        )