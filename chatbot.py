"""
===============================================================================
                            SmartEnrollAI
                             Chatbot Module
===============================================================================

Project     : SmartEnrollAI
Task ID     : AI-SS-001
Module      : Chatbot Integration
Version     : 1.0.0

Description
-----------
Central chatbot controller responsible for connecting all major SmartEnrollAI
components into one complete conversational workflow.

Architecture
------------

User Message
      ↓
NLP Processing
      ↓
Intent Classification
      ↓
Entity Extraction
      ↓
Dialog Management
      ↓
Field Validation
      ↓
Registration Management
      ↓
JSON Storage
      ↓
Bot Response

Responsibilities
----------------
- Receive chatbot messages from the frontend
- Validate incoming requests
- Validate user messages
- Perform NLP preprocessing
- Predict user intent
- Extract entities
- Send information to DialogManager
- Handle registration conversation flow
- Normalize classifier confidence
- Return structured JSON responses
- Handle unexpected errors safely

Frontend
--------
chat.html
chat.js

===============================================================================
"""

from flask import Blueprint, request, jsonify, render_template, session

import uuid

from logger import logger

from nlp_processor import NLPProcessor
from intent_classifier import IntentClassifier
from entity_extractor import EntityExtractor
from dialog_manager import DialogManager


# =============================================================================
# CHATBOT CONFIGURATION
# =============================================================================

MAX_MESSAGE_LENGTH = 2000


# =============================================================================
# CREATE BLUEPRINT
# =============================================================================

chatbot_bp = Blueprint(
    "chatbot",
    __name__,
    url_prefix="/chatbot"
)


# =============================================================================
# INITIALIZE CHATBOT COMPONENTS
# =============================================================================

nlp_processor = NLPProcessor()

intent_classifier = IntentClassifier()

entity_extractor = EntityExtractor()

dialog_managers = {}


logger.info(
    "SmartEnrollAI chatbot components initialized successfully."
)


# =============================================================================
# CHATBOT PAGE
# =============================================================================

@chatbot_bp.route("/", methods=["GET"])
def chat():
    """
    Render SmartEnrollAI chatbot page.

    Returns
    -------
    HTML
        Chatbot interface.
    """

    return render_template(
        "chat.html"
    )



# =============================================================================
# SESSION HELPER
# =============================================================================

def get_dialog_manager():
    """
    Return the DialogManager for the current user session.

    Each user receives an independent conversation and
    registration workflow.
    """

    user_id = session.get(
        "chat_session_id"
    )

    if not user_id:

        user_id = str(
            uuid.uuid4()
        )

        session["chat_session_id"] = user_id

    if user_id not in dialog_managers:

        dialog_managers[user_id] = DialogManager()

        logger.info(
            f"Created new DialogManager for session: {user_id}"
        )

    return dialog_managers[user_id]

# =============================================================================
# CHAT API
# =============================================================================

@chatbot_bp.route(
    "/message",
    methods=["POST"]
)
def chatbot_message():
    """
    Receive a user message and return an AI chatbot response.

    Expected JSON
    -------------

    {
        "message": "I want to register for an internship"
    }

    Successful Response
    -------------------

    {
        "response": "...",
        "intent": "...",
        "confidence": 0.95,
        "entities": {}
    }

    Error Response
    --------------

    {
        "response": "...",
        "error": "..."
    }
    """

    try:

        # =====================================================================
        # STEP 1: VALIDATE REQUEST FORMAT
        # =====================================================================

        if not request.is_json:

            logger.warning(
                "Chatbot request rejected: JSON data was not provided."
            )

            return jsonify({

                "response":
                    "Invalid request. JSON data is required.",

                "error":
                    "Request must contain JSON."

            }), 400


        # =====================================================================
        # STEP 2: GET JSON DATA
        # =====================================================================

        data = request.get_json(
            silent=True
        )


        if not isinstance(
            data,
            dict
        ):

            logger.warning(
                "Chatbot request rejected: invalid JSON payload."
            )

            return jsonify({

                "response":
                    "Invalid request data.",

                "error":
                    "JSON object expected."

            }), 400


        # =====================================================================
        # STEP 3: GET USER MESSAGE
        # =====================================================================

        user_message = data.get(
            "message",
            ""
        )


        # ---------------------------------------------------------------------
        # Validate message type
        # ---------------------------------------------------------------------

        if not isinstance(
            user_message,
            str
        ):

            logger.warning(
                "Chatbot request rejected: message is not text."
            )

            return jsonify({

                "response":
                    "Message must be text.",

                "error":
                    "Invalid message type."

            }), 400


        # ---------------------------------------------------------------------
        # Normalize message
        # ---------------------------------------------------------------------

        user_message = user_message.strip()


        # ---------------------------------------------------------------------
        # Validate empty message
        # ---------------------------------------------------------------------

        if not user_message:

            logger.info(
                "Empty chatbot message received."
            )

            return jsonify({

                "response":
                    "Please enter your message.",

                "error":
                    "Empty message."

            }), 400


        # ---------------------------------------------------------------------
        # Validate maximum message length
        # ---------------------------------------------------------------------

        if len(
            user_message
        ) > MAX_MESSAGE_LENGTH:

            logger.warning(
                "Chatbot request rejected: "
                "message exceeds maximum allowed length."
            )

            return jsonify({

                "response":
                    "Your message is too long. "
                    "Please keep it under 2000 characters.",

                "error":
                    "Message exceeds maximum length."

            }), 400


        # =====================================================================
        # STEP 4: LOG USER MESSAGE
        # =====================================================================

        logger.info(
            f"User Message: {user_message}"
        )


        # =====================================================================
        # STEP 5: NLP PREPROCESSING
        # =====================================================================

        processed_text = (
            nlp_processor.preprocess(
                user_message
            )
        )


        # ---------------------------------------------------------------------
        # Safety fallback
        # ---------------------------------------------------------------------

        if processed_text is None:

            processed_text = user_message


        logger.info(
            f"Processed Text: {processed_text}"
        )


        # =====================================================================
        # STEP 6: INTENT CLASSIFICATION
        # =====================================================================

        intent, confidence = (
            intent_classifier.predict(
                processed_text
            )
        )


        # ---------------------------------------------------------------------
        # Validate predicted intent
        # ---------------------------------------------------------------------

        if not isinstance(
            intent,
            str
        ):

            intent = "unknown"

        else:

            intent = intent.strip().lower()


        logger.info(
            f"Intent: {intent} | "
            f"Confidence: {confidence}"
        )


        # =====================================================================
        # STEP 7: ENTITY EXTRACTION
        # =====================================================================

        entities = (
            entity_extractor.extract(
                user_message
            )
        )


        # ---------------------------------------------------------------------
        # Safety fallback
        # ---------------------------------------------------------------------

        if not isinstance(
            entities,
            dict
        ):

            logger.warning(
                "EntityExtractor returned invalid data. "
                "Using an empty entity dictionary."
            )

            entities = {}


        logger.info(
            f"Entities: {entities}"
        )


        # =====================================================================
        # STEP 8: DIALOG MANAGEMENT
        # =====================================================================
        #
        # DialogManager controls:
        #
        # - General chatbot conversation
        # - Registration state
        # - Registration field collection
        # - Field-level validation
        # - Confirmation
        # - Registration saving
        #
        # Important:
        #
        # During registration, the user may enter simple values such as:
        #
        #     Himanshu Chavda
        #     himanshu@gmail.com
        #     9876543210
        #
        # These may have an "unknown" intent, but DialogManager uses the
        # current registration state and extracted entities to continue
        # the workflow correctly.
        # =====================================================================
        dialog_manager = get_dialog_manager()

        response = (
            dialog_manager.handle_message(
                intent=intent,
                entities=entities,
                user_message=user_message
            )
        )

        logger.info(
            f"Bot Response: {response}"
        )


        # =====================================================================
        # STEP 9: VALIDATE BOT RESPONSE
        # =====================================================================

        if response is None or not str(
            response
        ).strip():

            logger.error(
                "DialogManager returned an empty response."
            )

            response = (
                "I'm sorry, I couldn't process your request right now. "
                "Please ask me about internships, registration, "
                "eligibility, certificates, or student support."
            )


        # ---------------------------------------------------------------------
        # Convert response to string if necessary
        # ---------------------------------------------------------------------

        if not isinstance(
            response,
            str
        ):

            response = str(
                response
            )


        # =====================================================================
        # STEP 10: NORMALIZE CONFIDENCE
        # =====================================================================

        try:

            confidence = float(
                confidence
            )

        except (
            TypeError,
            ValueError
        ):

            logger.warning(
                "Invalid intent confidence received. "
                "Using 0.0."
            )

            confidence = 0.0


        # ---------------------------------------------------------------------
        # Keep confidence between 0 and 1
        # ---------------------------------------------------------------------

        confidence = max(
            0.0,
            min(
                confidence,
                1.0
            )
        )


        # =====================================================================
        # STEP 11: GET CURRENT CONVERSATION STATE
        # =====================================================================

        try:

            current_state = (
                dialog_manager.get_current_state()
            )

        except Exception:

            current_state = "unknown"


        # =====================================================================
        # STEP 12: RETURN SUCCESS RESPONSE
        # =====================================================================

        return jsonify({

            "response":
                response,

            "intent":
                intent,

            "confidence":
                confidence,

            "entities":
                entities,

            "state":
                current_state

        }), 200


    # =========================================================================
    # UNEXPECTED ERROR
    # =========================================================================

    except Exception as error:

        logger.exception(
            f"Chatbot Error: {error}"
        )

        return jsonify({

            "response":
                "Sorry, something went wrong while processing "
                "your message. Please try again.",

            "error":
                "Internal server error."

        }), 500


# =============================================================================
# CHATBOT RESET API
# =============================================================================

@chatbot_bp.route(
    "/reset",
    methods=["POST"]
)
def reset_chatbot():
    """
    Reset the current chatbot conversation.

    Clears:

    - Registration state
    - Registration data
    - Registration active flag
    - Conversation history
    """

    try:

        dialog_manager.reset()

        logger.info(
            "SmartEnrollAI chatbot conversation reset successfully."
        )

        return jsonify({

            "success":
                True,

            "message":
                "Chatbot conversation reset successfully.",

            "state":
                dialog_manager.get_current_state()

        }), 200


    except Exception as error:

        logger.exception(
            f"Chatbot reset error: {error}"
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to reset chatbot conversation."

        }), 500

# =============================================================================
# DEVELOPMENT TEST
# =============================================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("                    SmartEnrollAI")
    print("                    CHATBOT TEST")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # Create an independent DialogManager for development testing
    #
    # This test runs directly from Python and does not have access
    # to a Flask request or session.
    # -------------------------------------------------------------------------

    test_dialog_manager = DialogManager()


    # =========================================================================
    # TEST MESSAGES
    # =========================================================================

    test_messages = [

        "Hello",

        "What internships are available?",

        "Am I eligible?",

        "Tell me about certificates.",

        "I want to register"
    ]


    # =========================================================================
    # RUN TESTS
    # =========================================================================

    for message in test_messages:

        print()
        print("-" * 70)

        print(
            f"USER: {message}"
        )


        # ---------------------------------------------------------------------
        # NLP PREPROCESSING
        # ---------------------------------------------------------------------

        processed_text = (
            nlp_processor.preprocess(
                message
            )
        )

        if processed_text is None:

            processed_text = message


        # ---------------------------------------------------------------------
        # INTENT CLASSIFICATION
        # ---------------------------------------------------------------------

        intent, confidence = (
            intent_classifier.predict(
                processed_text
            )
        )

        if not isinstance(
            intent,
            str
        ):

            intent = "unknown"

        else:

            intent = intent.strip().lower()


        # ---------------------------------------------------------------------
        # ENTITY EXTRACTION
        # ---------------------------------------------------------------------

        entities = (
            entity_extractor.extract(
                message
            )
        )

        if not isinstance(
            entities,
            dict
        ):

            entities = {}


        # ---------------------------------------------------------------------
        # DIALOG MANAGEMENT
        #
        # Use the independent test DialogManager instead of
        # get_dialog_manager(), because Flask session is unavailable
        # during direct Python execution.
        # ---------------------------------------------------------------------

        response = (
            test_dialog_manager.handle_message(
                intent=intent,
                entities=entities,
                user_message=message
            )
        )


        # ---------------------------------------------------------------------
        # PRINT RESULTS
        # ---------------------------------------------------------------------

        print(
            f"PROCESSED TEXT: {processed_text}"
        )

        print(
            f"INTENT        : {intent}"
        )

        print(
            f"CONFIDENCE    : {confidence}"
        )

        print(
            f"ENTITIES      : {entities}"
        )

        print(
            f"STATE         : "
            f"{test_dialog_manager.get_current_state()}"
        )

        print()

        print(
            f"BOT: {response}"
        )


    print()
    print("=" * 70)
    print("                CHATBOT TEST COMPLETED")
    print("=" * 70)