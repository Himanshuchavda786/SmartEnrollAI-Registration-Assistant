"""
===============================================================================
SmartEnrollAI
NLP Processor
===============================================================================

File:
    nlp_processor.py

Purpose:
    Provides Natural Language Processing preprocessing for SmartEnrollAI.

Responsibilities:
    • Validate user input
    • Convert text to lowercase
    • Remove URLs
    • Remove unnecessary special characters
    • Normalize whitespace
    • Tokenize text
    • Remove English stopwords
    • Remove chatbot-specific stopwords
    • Remove unnecessary numeric/single-character tokens
    • Lemmatize words
    • Return ML-ready processed text

Used by:
    chatbot.py

Expected usage:

    from nlp_processor import NLPProcessor

    processor = NLPProcessor()

    processed_text = processor.preprocess(
        "I want to register for an AI internship"
    )

Example:

    Input:
        "Hello! I want to register for an AI internship."

    Output:
        "hello want register ai internship"

Author:
    Himanshu Chavda
===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

import re
from typing import List

import nltk

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


# =============================================================================
# NLTK RESOURCE CONFIGURATION
# =============================================================================

REQUIRED_NLTK_RESOURCES = {

    "punkt": "tokenizers/punkt",

    "punkt_tab": "tokenizers/punkt_tab",

    "stopwords": "corpora/stopwords",

    "wordnet": "corpora/wordnet",

    "omw-1.4": "corpora/omw-1.4"

}


# =============================================================================
# DOWNLOAD NLTK RESOURCES
# =============================================================================

def download_nltk_resources():
    """
    Check and download required NLTK resources.

    Resources are downloaded only when they are missing.
    """

    for package_name, resource_path in REQUIRED_NLTK_RESOURCES.items():

        try:

            nltk.data.find(resource_path)

        except LookupError:

            print(
                f"Downloading NLTK resource: {package_name}"
            )

            try:

                nltk.download(
                    package_name,
                    quiet=True
                )

            except Exception as error:

                print(
                    f"Failed to download "
                    f"{package_name}: {error}"
                )


# =============================================================================
# INITIALIZE NLTK
# =============================================================================

download_nltk_resources()


# =============================================================================
# NLP PROCESSOR
# =============================================================================

class NLPProcessor:
    """
    Handles NLP preprocessing operations for SmartEnrollAI.

    Pipeline:

        Raw Text
            ↓
        Clean Text
            ↓
        Tokenization
            ↓
        Stopword Removal
            ↓
        Lemmatization
            ↓
        Processed Text
    """

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(self):

        # ---------------------------------------------------------------------
        # Load standard English stopwords
        # ---------------------------------------------------------------------

        try:

            nltk_stopwords = set(
                stopwords.words("english")
            )

        except LookupError:

            nltk.download(
                "stopwords",
                quiet=True
            )

            nltk_stopwords = set(
                stopwords.words("english")
            )


        # ---------------------------------------------------------------------
        # SmartEnrollAI custom stopwords
        #
        # These words usually don't provide useful information
        # for intent classification.
        # ---------------------------------------------------------------------

        custom_stopwords = {

            "please",
            "kindly",
            "actually",
            "really",
            "just",
            "hey",
            "hello",
            "hi",
            "thanks",
            "thank"

        }


        # ---------------------------------------------------------------------
        # Combine stopwords
        # ---------------------------------------------------------------------

        self.stop_words = (
            nltk_stopwords.union(
                custom_stopwords
            )
        )


        # ---------------------------------------------------------------------
        # Initialize lemmatizer
        # ---------------------------------------------------------------------

        self.lemmatizer = (
            WordNetLemmatizer()
        )


    # =========================================================================
    # STEP 1 — CLEAN TEXT
    # =========================================================================

    def clean_text(
        self,
        text: str
    ) -> str:
        """
        Clean raw user text.

        Operations:
            • Validate input
            • Convert to lowercase
            • Remove URLs
            • Remove special characters
            • Normalize spaces

        Parameters
        ----------
        text : str
            Raw user message.

        Returns
        -------
        str
            Cleaned text.
        """

        # ---------------------------------------------------------------------
        # Validate datatype
        # ---------------------------------------------------------------------

        if not isinstance(
            text,
            str
        ):

            return ""


        # ---------------------------------------------------------------------
        # Remove surrounding spaces
        # ---------------------------------------------------------------------

        text = text.strip()


        if not text:

            return ""


        # ---------------------------------------------------------------------
        # Convert to lowercase
        # ---------------------------------------------------------------------

        text = text.lower()


        # ---------------------------------------------------------------------
        # Remove URLs
        # ---------------------------------------------------------------------

        text = re.sub(
            r"https?://\S+|www\.\S+",
            " ",
            text
        )


        # ---------------------------------------------------------------------
        # Keep letters, numbers and spaces
        #
        # This prevents punctuation from affecting the classifier.
        # ---------------------------------------------------------------------

        text = re.sub(
            r"[^a-z0-9\s]",
            " ",
            text
        )


        # ---------------------------------------------------------------------
        # Normalize multiple spaces
        # ---------------------------------------------------------------------

        text = re.sub(
            r"\s+",
            " ",
            text
        ).strip()


        return text


    # =========================================================================
    # STEP 2 — TOKENIZATION
    # =========================================================================

    def tokenize(
        self,
        text: str
    ) -> List[str]:
        """
        Convert cleaned text into individual word tokens.

        Example:

            "internship registration"

        becomes:

            ["internship", "registration"]
        """

        if not text:

            return []


        try:

            return word_tokenize(
                text
            )

        except LookupError:

            # ---------------------------------------------------------------
            # Fallback in case tokenizer resources are missing
            # ---------------------------------------------------------------

            nltk.download(
                "punkt",
                quiet=True
            )

            try:

                nltk.download(
                    "punkt_tab",
                    quiet=True
                )

            except Exception:
                pass


            return word_tokenize(
                text
            )


    # =========================================================================
    # STEP 3 — STOPWORD REMOVAL
    # =========================================================================

    def remove_stopwords(
        self,
        tokens: List[str]
    ) -> List[str]:
        """
        Remove unnecessary words.

        Removes:
            • English stopwords
            • Custom chatbot stopwords
            • Single-character tokens
            • Numeric-only tokens
        """

        if not tokens:

            return []


        filtered_tokens = []


        for token in tokens:

            # -----------------------------------------------------------------
            # Normalize token
            # -----------------------------------------------------------------

            token = token.strip().lower()


            if not token:

                continue


            # -----------------------------------------------------------------
            # Remove stopwords
            # -----------------------------------------------------------------

            if token in self.stop_words:

                continue


            # -----------------------------------------------------------------
            # Remove single characters
            # -----------------------------------------------------------------

            if len(token) <= 1:

                continue


            # -----------------------------------------------------------------
            # Remove pure numbers
            # -----------------------------------------------------------------

            if token.isdigit():

                continue


            filtered_tokens.append(
                token
            )


        return filtered_tokens


    # =========================================================================
    # STEP 4 — LEMMATIZATION
    # =========================================================================

    def lemmatize(
        self,
        tokens: List[str]
    ) -> List[str]:
        """
        Convert words to their base/dictionary form.

        Example:

            registrations → registration

            students → student

            certificates → certificate
        """

        if not tokens:

            return []


        lemmatized_tokens = []


        for token in tokens:

            try:

                lemma = (
                    self.lemmatizer.lemmatize(
                        token
                    )
                )

            except LookupError:

                nltk.download(
                    "wordnet",
                    quiet=True
                )

                lemma = (
                    self.lemmatizer.lemmatize(
                        token
                    )
                )


            if lemma:

                lemmatized_tokens.append(
                    lemma
                )


        return lemmatized_tokens


    # =========================================================================
    # COMPLETE PREPROCESSING PIPELINE
    # =========================================================================

    def preprocess(
        self,
        text: str
    ) -> str:
        """
        Run the complete NLP preprocessing pipeline.

        Pipeline:

            Raw Text
                ↓
            Clean
                ↓
            Tokenize
                ↓
            Remove Stopwords
                ↓
            Lemmatize
                ↓
            Final String

        Example:

            Input:
                "Hello! I want to register for an AI internship."

            Output:
                "want register ai internship"
        """

        # ---------------------------------------------------------------------
        # Step 1 — Clean
        # ---------------------------------------------------------------------

        cleaned_text = (
            self.clean_text(
                text
            )
        )


        if not cleaned_text:

            return ""


        # ---------------------------------------------------------------------
        # Step 2 — Tokenize
        # ---------------------------------------------------------------------

        tokens = (
            self.tokenize(
                cleaned_text
            )
        )


        # ---------------------------------------------------------------------
        # Step 3 — Remove stopwords
        # ---------------------------------------------------------------------

        tokens = (
            self.remove_stopwords(
                tokens
            )
        )


        # ---------------------------------------------------------------------
        # Step 4 — Lemmatize
        # ---------------------------------------------------------------------

        tokens = (
            self.lemmatize(
                tokens
            )
        )


        # ---------------------------------------------------------------------
        # Step 5 — Convert tokens back to string
        # ---------------------------------------------------------------------

        processed_text = " ".join(
            tokens
        )


        return processed_text


# =============================================================================
# TESTING
# =============================================================================

if __name__ == "__main__":

    print(
        "\n" + "=" * 70
    )

    print(
        "SmartEnrollAI - NLP Processor Test"
    )

    print(
        "=" * 70
    )


    processor = NLPProcessor()


    while True:

        try:

            sentence = input(
                "\nEnter Text: "
            )

        except KeyboardInterrupt:

            print(
                "\n\nClosing NLP Processor..."
            )

            break


        # ---------------------------------------------------------------------
        # Exit
        # ---------------------------------------------------------------------

        if sentence.lower().strip() == "exit":

            print(
                "\nClosing NLP Processor..."
            )

            break


        # ---------------------------------------------------------------------
        # Original
        # ---------------------------------------------------------------------

        print(
            "\nOriginal:"
        )

        print(
            sentence
        )


        # ---------------------------------------------------------------------
        # Clean
        # ---------------------------------------------------------------------

        cleaned = (
            processor.clean_text(
                sentence
            )
        )

        print(
            "\nCleaned:"
        )

        print(
            cleaned
        )


        # ---------------------------------------------------------------------
        # Tokenize
        # ---------------------------------------------------------------------

        tokens = (
            processor.tokenize(
                cleaned
            )
        )

        print(
            "\nTokens:"
        )

        print(
            tokens
        )


        # ---------------------------------------------------------------------
        # Stopword removal
        # ---------------------------------------------------------------------

        filtered_tokens = (
            processor.remove_stopwords(
                tokens
            )
        )

        print(
            "\nWithout Stopwords:"
        )

        print(
            filtered_tokens
        )


        # ---------------------------------------------------------------------
        # Lemmatization
        # ---------------------------------------------------------------------

        lemmatized_tokens = (
            processor.lemmatize(
                filtered_tokens
            )
        )

        print(
            "\nLemmatized:"
        )

        print(
            lemmatized_tokens
        )


        # ---------------------------------------------------------------------
        # Final result
        # ---------------------------------------------------------------------

        final_text = " ".join(
            lemmatized_tokens
        )

        print(
            "\nFinal Output:"
        )

        print(
            final_text
        )


        print(
            "\n" + "=" * 70
        )