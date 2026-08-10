"""
===============================================================================
SmartEnrollAI
Dialog Management Module
===============================================================================

Purpose
-------
Controls chatbot conversation after intent classification and entity extraction.

Responsibilities
----------------
1. Manage conversation state
2. Handle internship registration
3. Collect student information
4. Validate registration fields
5. Confirm registration details
6. Save registration using RegistrationManager
7. Provide internship guidance
8. Provide certificate information
9. Handle eligibility questions
10. Handle FAQ/general support
11. Maintain conversation memory
12. Generate professional chatbot responses

Architecture
------------

chatbot.py
    ↓
DialogManager
    ↓
RegistrationManager
    ↓
JSONManager
    ↓
registrations.json

Registration Flow
-----------------

START
  ↓
COLLECT_NAME
  ↓
COLLECT_EMAIL
  ↓
COLLECT_PHONE
  ↓
COLLECT_COLLEGE
  ↓
COLLECT_COURSE
  ↓
COLLECT_PROGRAM
  ↓
COLLECT_SKILLS
  ↓
CONFIRM
  ↓
SAVE
  ↓
COMPLETED

Author
------
Himanshu Chavda
===============================================================================
"""

from logger import logger
from registration import RegistrationManager
from validator import Validator


class DialogManager:

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(self):
        """
        Initialize SmartEnrollAI conversation manager.
        """

        # ---------------------------------------------------------------------
        # Student registration information
        # ---------------------------------------------------------------------

        self.user_data = {}

        # ---------------------------------------------------------------------
        # Registration states
        # ---------------------------------------------------------------------

        self.current_state = "start"

        # ---------------------------------------------------------------------
        # Registration flag
        # ---------------------------------------------------------------------

        self.registration_active = False

        # ---------------------------------------------------------------------
        # Conversation history
        # ---------------------------------------------------------------------

        self.conversation_history = []

        # ---------------------------------------------------------------------
        # Registration business manager
        # ---------------------------------------------------------------------

        self.registration_manager = RegistrationManager()

        logger.info(
            "DialogManager initialized successfully."
        )

    # =========================================================================
    # MAIN MESSAGE HANDLER
    # =========================================================================

    def handle_message(
            self,
            intent,
            entities=None,
            user_message=""):
        """
        Main entry point used by chatbot.py.

        Parameters
        ----------
        intent : str
            Predicted intent from IntentClassifier.

        entities : dict
            Entities extracted by EntityExtractor.

        Returns
        -------
        str
            Professional chatbot response.
        """

        if entities is None:
            entities = {}

        if not isinstance(
                user_message,
                str
        ):
            user_message = ""

        user_message = user_message.strip()

        # ---------------------------------------------------------------------
        # Validate intent
        # ---------------------------------------------------------------------

        if not isinstance(intent, str):
            intent = "unknown"

        intent = intent.strip().lower()

        # ---------------------------------------------------------------------
        # Validate entities
        # ---------------------------------------------------------------------

        if not isinstance(entities, dict):
            entities = {}

        # ---------------------------------------------------------------------
        # Active registration flow
        #
        # Important:
        # Do not save entities globally before checking the current state.
        # Each registration state validates and saves its own information.
        # ---------------------------------------------------------------------

        if self.registration_active:
            self.conversation_history.append(
                {
                    "intent": intent,
                    "entities": entities,
                    "state": self.current_state,
                    "user_message": user_message
                }
            )

            logger.info(
                f"Registration Flow | "
                f"State: {self.current_state} | "
                f"Intent: {intent} | "
                f"Entities: {entities} | "
                f"Message: {user_message}"
            )

            return self.handle_registration_flow(
                intent=intent,
                entities=entities,
                user_message=user_message
            )

        # ---------------------------------------------------------------------
        # Save extracted entities for normal conversation
        # ---------------------------------------------------------------------

        self.save_entities(entities)

        # ---------------------------------------------------------------------
        # Save conversation information
        # ---------------------------------------------------------------------

        self.conversation_history.append(
            {
                "intent": intent,
                "entities": entities
            }
        )

        logger.info(
            f"DialogManager | "
            f"Intent: {intent} | "
            f"Entities: {entities}"
        )

        # =====================================================================
        # REGISTRATION INTENTS
        # =====================================================================

        if self.is_registration_intent(intent):

            return self.start_registration()

        # =====================================================================
        # GREETING
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "greeting",
                "hello",
                "hi",
                "welcome"
            ]
        ):

            return self.greeting_response()

        # =====================================================================
        # GOODBYE
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "goodbye",
                "bye",
                "exit"
            ]
        ):

            return (
                "It was great assisting you! 😊\n\n"
                "If you need help with internships, registration, "
                "eligibility, certificates, or student support, "
                "I'm always here for you.\n\n"
                "Have a wonderful day! 🚀"
            )

        # =====================================================================
        # INTERNSHIP INFORMATION
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "internship_info",
                "internships",
                "available_internships",
                "internship_domains",
                "internship_details"
            ]
        ):

            return self.internship_information()

        # =====================================================================
        # INTERNSHIP DOMAIN
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "internship_domain",
                "internship_category",
                "domain"
            ]
        ):

            return self.internship_domain_response(
                entities
            )

        # =====================================================================
        # ELIGIBILITY
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "eligibility",
                "eligibility_check",
                "internship_eligibility",
                "who_can_apply"
            ]
        ):

            return self.eligibility_response()

        # =====================================================================
        # CERTIFICATE
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "certificate",
                "certificate_info",
                "certificate_details",
                "certificate_policy"
            ]
        ):

            return self.certificate_response()

        # =====================================================================
        # DURATION
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "duration",
                "internship_duration",
                "internship_period"
            ]
        ):

            return (
                "Internship duration can vary depending on the "
                "program and internship track.\n\n"
                "If you tell me the internship domain you're "
                "interested in, I can guide you through the "
                "registration process."
            )

        # =====================================================================
        # SKILLS
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "skills",
                "required_skills",
                "skills_required"
            ]
        ):

            return self.skills_response(
                entities
            )

        # =====================================================================
        # APPLICATION STATUS
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "application_status",
                "registration_status",
                "status"
            ]
        ):

            return self.application_status()

        # =====================================================================
        # HELP
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "help",
                "support",
                "faq",
                "general_help"
            ]
        ):

            return self.help_response()

        # =====================================================================
        # THANK YOU
        # =====================================================================

        if self.is_intent(
            intent,
            [
                "thanks",
                "thank_you"
            ]
        ):

            return (
                "You're very welcome! 😊\n\n"
                "I'm happy to help. You can ask me about "
                "internships, registration, eligibility, "
                "certificates, or application support."
            )

        # =====================================================================
        # UNKNOWN
        # =====================================================================

        return self.unknown_response()

    # =========================================================================
    # INTENT HELPER
    # =========================================================================

    def is_intent(
        self,
        intent,
        possible_intents
    ):
        """
        Check whether predicted intent belongs to a group.
        """

        return intent in possible_intents

    # =========================================================================
    # REGISTRATION INTENT CHECK
    # =========================================================================

    def is_registration_intent(
        self,
        intent
    ):
        """
        Detect registration-related intents.
        """

        registration_intents = [

            "registration",
            "register",
            "registration_request",
            "register_internship",
            "internship_registration",
            "apply",
            "application",
            "apply_internship",
            "start_registration"

        ]

        return intent in registration_intents

    # =========================================================================
    # GREETING
    # =========================================================================

    def greeting_response(self):
        """
        Return professional greeting.
        """

        return (
            "Hello 👋 Welcome to **SmartEnrollAI**!\n\n"
            "I'm your AI internship assistant. I can help you with:\n\n"
            "• 🎯 Internship opportunities\n"
            "• 📝 Registration\n"
            "• 🎓 Eligibility\n"
            "• 💼 Internship domains\n"
            "• 💻 Required skills\n"
            "• 📜 Certificates\n"
            "• 📋 Application support\n\n"
            "How can I help you today? 😊"
        )

    # =========================================================================
    # START REGISTRATION
    # =========================================================================

    def start_registration(self):
        """
        Start internship registration workflow.
        """

        # ---------------------------------------------------------------------
        # Start with clean registration data
        # ---------------------------------------------------------------------

        self.user_data = {}

        self.registration_active = True

        self.current_state = "collect_name"

        logger.info(
            "SmartEnrollAI registration flow started."
        )

        return (
            "🎓 **Welcome to SmartEnrollAI Registration!**\n\n"
            "Great! I'll help you complete your internship "
            "registration step by step. 🚀\n\n"
            "It will only take a moment.\n\n"
            "👤 **First, what is your full name?**\n\n"
            "Example: Himanshu Chavda"
        )

    # =========================================================================
    # REGISTRATION FLOW
    # =========================================================================

    def handle_registration_flow(
        self,
        intent,
        entities,
        user_message=""
    ):
        """
        Control internship registration step by step.
        """

        if not isinstance(
                user_message,
                str
        ):
            user_message = ""

        user_message = user_message.strip()

        # =====================================================================
        # CANCEL REGISTRATION
        # =====================================================================

        if self.is_cancel_message(
            intent,
            entities
        ):

            self.registration_active = False

            self.current_state = "start"

            self.user_data = {}

            return (
                "❌ **Registration Cancelled**\n\n"
                "No registration has been saved.\n\n"
                "Whenever you're ready, just say:\n"
                "**I want to register** 😊"
            )

        # =====================================================================
        # COLLECT NAME
        # =====================================================================

        if self.current_state == "collect_name":

            name = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "name",
                    "full_name"
                ],
                user_message=user_message
            )

            if not name:
                return (
                    "I didn't catch your full name. 😊\n\n"
                    "Please enter your name.\n\n"
                    "Example: **Himanshu Chavda**"
                )

            is_valid, message = Validator.validate_name(
                name
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please enter your full name again."
                )

            self.user_data["full_name"] = (
                self.registration_manager.normalize_name(
                    name
                )
            )

            self.current_state = "collect_email"

            return (
                f"Nice to meet you, "
                f"**{self.user_data['full_name']}**! 😊\n\n"
                "📧 **Please enter your email address.**\n\n"
                "Example: himanshu@gmail.com"
            )

        # =====================================================================
        # COLLECT EMAIL
        # =====================================================================

        if self.current_state == "collect_email":

            email = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "email"
                ],
                user_message=user_message
            )

            if not email:
                return (
                    "📧 Please provide your email address.\n\n"
                    "Example: **himanshu@gmail.com**"
                )

            is_valid, message = Validator.validate_email(
                email
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please enter a valid email address."
                )

            email = (
                self.registration_manager.normalize_email(
                    email
                )
            )

            # -----------------------------------------------------------------
            # Check duplicate registration
            # -----------------------------------------------------------------

            if self.registration_manager.is_email_registered(
                email
            ):

                return (
                    "⚠️ This email address is already registered.\n\n"
                    "Please enter another email address "
                    "or use a different email."
                )

            self.user_data["email"] = email

            self.current_state = "collect_phone"

            return (
                "Perfect! 📧 Your email has been saved.\n\n"
                "📱 **Please enter your 10-digit mobile number.**\n\n"
                "Example: 9876543210"
            )

        # =====================================================================
        # COLLECT PHONE
        # =====================================================================

        if self.current_state == "collect_phone":

            phone = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "phone",
                    "mobile",
                    "mobile_number"
                ],
                user_message=user_message
            )

            if not phone:
                return (
                    "📱 Please enter your 10-digit mobile number.\n\n"
                    "Example: **9876543210**"
                )

            is_valid, message = Validator.validate_phone(
                phone
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please enter your mobile number again."
                )

            self.user_data["phone"] = (
                self.registration_manager.normalize_phone(
                    phone
                )
            )

            self.current_state = "collect_college"

            return (
                "Great! 📱 Your phone number has been saved.\n\n"
                "🎓 **Which college or university are you "
                "studying at?**"
            )

        # =====================================================================
        # COLLECT COLLEGE
        # =====================================================================

        if self.current_state == "collect_college":

            college = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "college",
                    "university",
                    "institution"
                ],
                user_message=user_message
            )

            if not college:
                return (
                    "🎓 Please enter the name of your "
                    "college or university."
                )

            is_valid, message = Validator.validate_college(
                college
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please enter your college information again."
                )

            self.user_data["college"] = (
                self.registration_manager.normalize_text(
                    college
                )
            )

            self.current_state = "collect_course"

            return (
                "Excellent! 🎓 Your college information "
                "has been saved.\n\n"
                "📚 **What is your course or branch?**\n\n"
                "Example: Computer Engineering"
            )

        # =====================================================================
        # COLLECT COURSE
        # =====================================================================

        if self.current_state == "collect_course":

            course = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "course",
                    "degree",
                    "branch"
                ],
                user_message=user_message
            )

            if not course:
                return (
                    "📚 Please tell me your course or branch.\n\n"
                    "Example: **Computer Engineering**"
                )

            is_valid, message = Validator.validate_course(
                course
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please enter your course again."
                )

            self.user_data["course"] = (
                self.registration_manager.normalize_text(
                    course
                )
            )

            self.current_state = "collect_program"

            return (
                "Great! 📚 Your course information "
                "has been saved.\n\n"
                "💼 **Which internship program would you like "
                "to register for?**\n\n"
                "Example: Artificial Intelligence"
            )

        # =====================================================================
        # COLLECT PROGRAM
        # =====================================================================

        if self.current_state == "collect_program":

            program = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "program",
                    "internship",
                    "internship_program",
                    "domain"
                ],
                user_message=user_message
            )

            if not program:
                return (
                    "💼 Please tell me which internship program "
                    "you want to join.\n\n"
                    "Example: **Artificial Intelligence**"
                )

            is_valid, message = Validator.validate_program(
                program
            )

            if not is_valid:
                return (
                    f"⚠️ {message}\n\n"
                    "Please select a valid internship program."
                )

            self.user_data["program"] = (
                self.registration_manager.normalize_text(
                    program
                )
            )

            self.current_state = "collect_skills"

            return (
                "Excellent choice! 🎯\n\n"
                f"You selected **{self.user_data['program']}**.\n\n"
                "💻 **Please tell me your technical skills.**\n\n"
                "You can enter multiple skills separated by commas.\n\n"
                "Example: Python, Machine Learning, SQL\n\n"
                "You can also type **skip** if you want to continue "
                "without adding skills."
            )

        # =====================================================================
        # COLLECT SKILLS
        # =====================================================================

        if self.current_state == "collect_skills":

            skills = self.get_registration_input(
                entities=entities,
                possible_keys=[
                    "skills",
                    "skill"
                ],
                user_message=user_message
            )

            if not skills:

                self.user_data["skills"] = []

            elif isinstance(
                skills,
                str
            ) and skills.strip().lower() in [
                "skip",
                "no",
                "none",
                "not now"
            ]:

                self.user_data["skills"] = []

            else:

                is_valid, message = Validator.validate_skills(
                    skills
                )

                if not is_valid:
                    return (
                        f"⚠️ {message}\n\n"
                        "Please enter your skills separated by commas.\n\n"
                        "Example: Python, SQL, Machine Learning"
                    )

                self.user_data["skills"] = (
                    self.registration_manager.normalize_skills(
                        skills
                    )
                )

            self.current_state = "confirm"

            return self.registration_confirmation()

        # =====================================================================
        # CONFIRM REGISTRATION
        # =====================================================================

        if self.current_state == "confirm":

            if self.is_confirmation_yes(
                intent,
                entities,
                user_message
            ):

                return self.save_registration()

            if self.is_confirmation_no(
                intent,
                entities,
                user_message
            ):

                self.registration_active = False

                self.current_state = "start"

                self.user_data = {}

                return (
                    "❌ **Registration Cancelled**\n\n"
                    "Your information has not been saved.\n\n"
                    "If you want to register later, simply say:\n"
                    "**I want to register** 😊"
                )

            return (
                "Please confirm your registration. 😊\n\n"
                "Type **YES** to save your registration.\n"
                "Type **NO** to cancel."
            )

        # =====================================================================
        # COMPLETED
        # =====================================================================

        if self.current_state == "completed":

            return (
                "🎉 Your registration has already been completed!\n\n"
                "If you would like to start another registration, "
                "please say **register again**."
            )

        # =====================================================================
        # FALLBACK
        # =====================================================================

        self.current_state = "collect_name"

        return (
            "Let's continue your registration. 😊\n\n"
            "👤 Please enter your full name."
        )

    # =========================================================================
    # SAVE REGISTRATION
    # =========================================================================

    def save_registration(self):
        """
        Save collected registration information through
        RegistrationManager.

        Flow
        ----

        DialogManager
              ↓
        RegistrationManager.create_registration()
              ↓
        JSONManager
              ↓
        registrations.json
        """

        self.current_state = "save"

        logger.info(
            "Saving registration through RegistrationManager."
        )

        result = (
            self.registration_manager.create_registration(
                self.user_data
            )
        )

        # ---------------------------------------------------------------------
        # Registration failed
        # ---------------------------------------------------------------------

        if not result.get(
            "success"
        ):

            message = result.get(
                "message",
                "Registration could not be completed."
            )

            logger.warning(
                f"Registration failed: {message}"
            )

            # Duplicate email
            if result.get("registration"):

                return (
                    "⚠️ **Registration Could Not Be Completed**\n\n"
                    f"{message}\n\n"
                    "Please start again with a different email address."
                )

            # Missing or invalid data
            self.current_state = "collect_name"

            return (
                "⚠️ **Registration Could Not Be Completed**\n\n"
                f"{message}\n\n"
                "Let's try again from the beginning.\n\n"
                "👤 Please enter your full name."
            )

        # ---------------------------------------------------------------------
        # Registration successful
        # ---------------------------------------------------------------------

        registration = result.get(
            "registration",
            {}
        )

        self.current_state = "completed"

        self.registration_active = False

        registration_id = registration.get(
            "registration_id",
            "Not Available"
        )

        logger.info(
            f"Registration completed successfully: "
            f"{registration_id}"
        )

        return self.registration_success_response(
            registration
        )

    # =========================================================================
    # REGISTRATION CONFIRMATION
    # =========================================================================

    def registration_confirmation(self):
        """
        Generate registration confirmation screen.
        """

        skills = self.user_data.get(
            "skills",
            []
        )

        if isinstance(
            skills,
            list
        ):

            skill_text = (
                ", ".join(skills)
                if skills
                else "Not provided"
            )

        else:

            skill_text = str(
                skills
            )

        return (
            "📋 **Please Confirm Your Registration**\n\n"

            f"👤 **Name:** "
            f"{self.user_data.get('full_name', 'Not provided')}\n\n"

            f"📧 **Email:** "
            f"{self.user_data.get('email', 'Not provided')}\n\n"

            f"📱 **Phone:** "
            f"{self.user_data.get('phone', 'Not provided')}\n\n"

            f"🎓 **College:** "
            f"{self.user_data.get('college', 'Not provided')}\n\n"

            f"📚 **Course:** "
            f"{self.user_data.get('course', 'Not provided')}\n\n"

            f"💼 **Program:** "
            f"{self.user_data.get('program', 'Not provided')}\n\n"

            f"💻 **Skills:** "
            f"{skill_text}\n\n"

            "━━━━━━━━━━━━━━━━━━━━\n\n"

            "Please review your information carefully.\n\n"

            "✅ Type **YES** to confirm and complete registration.\n"
            "❌ Type **NO** to cancel."
        )

    # =========================================================================
    # REGISTRATION SUCCESS RESPONSE
    # =========================================================================

    def registration_success_response(
        self,
        registration
    ):
        """
        Generate attractive successful registration response.
        """

        registration_id = registration.get(
            "registration_id",
            "Not Available"
        )

        full_name = registration.get(
            "full_name",
            "Student"
        )

        email = registration.get(
            "email",
            ""
        )

        program = registration.get(
            "program",
            ""
        )

        status = registration.get(
            "status",
            ""
        )

        return (
            "🎉 **REGISTRATION COMPLETED SUCCESSFULLY!** 🎉\n\n"

            f"Congratulations, **{full_name}**! 🚀\n\n"

            "Your internship registration has been successfully "
            "submitted and saved in the SmartEnrollAI system. ✅\n\n"

            "━━━━━━━━━━━━━━━━━━━━\n\n"

            f"🆔 **Registration ID:** `{registration_id}`\n\n"

            f"👤 **Name:** {full_name}\n"
            f"📧 **Email:** {email}\n"
            f"💼 **Program:** {program}\n"
            f"📋 **Status:** {status}\n\n"

            "━━━━━━━━━━━━━━━━━━━━\n\n"

            "📌 Please save your Registration ID for future "
            "reference.\n\n"

            "Thank you for choosing **SmartEnrollAI**! 💙\n\n"

            "We wish you the very best for your internship journey! 🌟"
        )

    # =========================================================================
    # ENTITY HELPER
    # =========================================================================

    def get_entity_value(
        self,
        entities,
        possible_keys
    ):
        """
        Return the first valid value from possible entity keys.
        """

        if not isinstance(
            entities,
            dict
        ):

            return None

        for key in possible_keys:

            value = entities.get(
                key
            )

            if value is None:
                continue

            if isinstance(
                value,
                str
            ):

                value = value.strip()

                if not value:
                    continue

            return value

        return None

    # =========================================================================
    # REGISTRATION INPUT HELPER
    # =========================================================================

    def get_registration_input(
            self,
            entities,
            possible_keys,
            user_message=""
    ):
        """
        Get registration input.

        Priority:

        1. Extracted entity
        2. Original user message

        This allows registration to continue even when
        intent classification or entity extraction fails.
        """

        value = self.get_entity_value(
            entities,
            possible_keys
        )

        if value is not None:
            return value

        if isinstance(
                user_message,
                str
        ):

            user_message = user_message.strip()

            if user_message:
                return user_message

        return None

    # =========================================================================
    # CONFIRMATION HELPERS
    # =========================================================================

    def is_confirmation_yes(
        self,
        intent,
        entities,
        user_message=""
    ):
        """
        Detect positive registration confirmation.
        """

        yes_values = [
            "yes",
            "y",
            "confirm",
            "confirmed",
            "continue",
            "proceed",
            "okay",
            "ok"
        ]

        if intent in yes_values:
            return True

        if isinstance(user_message, str):

            message = user_message.strip().lower()

            if message in yes_values:
                return True

        for key in [
            "confirmation",
            "confirm",
            "response"
        ]:

            value = entities.get(
                key
            )

            if value:

                value = str(value).strip().lower()

                if value in yes_values:
                    return True

        return False

    # =========================================================================

    def is_confirmation_no(
        self,
        intent,
        entities,
        user_message=""):
        """
        Detect negative registration confirmation.
        """

        no_values = [
            "no",
            "n",
            "cancel",
            "cancel_registration",
            "stop"
        ]

        if intent in no_values:
            return True

        if isinstance(user_message, str):

            message = user_message.strip().lower()

            if message in no_values:
                return True

        for key in [
            "confirmation",
            "confirm",
            "response"
        ]:

            value = entities.get(
                key
            )

            if value:

                value = str(value).strip().lower()

                if value in no_values:
                    return True

        return False

    # =========================================================================

    def is_cancel_message(
        self,
        intent,
        entities
    ):
        """
        Detect registration cancellation during collection.
        """

        cancel_intents = [
            "cancel",
            "cancel_registration",
            "stop_registration",
            "exit_registration"
        ]

        if intent in cancel_intents:
            return True

        value = entities.get(
            "action"
        )

        if value:

            return str(
                value
            ).strip().lower() in [
                "cancel",
                "stop",
                "exit"
            ]

        return False

    # =========================================================================
    # SAVE ENTITIES
    # =========================================================================

    def save_entities(
        self,
        entities
    ):
        """
        Save valid extracted entities.

        Used for general conversation context.
        """

        if not isinstance(
            entities,
            dict
        ):

            return

        for key, value in entities.items():

            if value is None:
                continue

            if isinstance(
                value,
                str
            ):

                value = value.strip()

                if not value:
                    continue

            self.user_data[key] = value

    # =========================================================================
    # INTERNSHIP INFORMATION
    # =========================================================================

    def internship_information(self):

        return (
            "🚀 **Internship Opportunities at SmartEnrollAI**\n\n"

            "💡 Popular domains include:\n\n"

            "• 🤖 Artificial Intelligence\n"
            "• 🧠 Machine Learning\n"
            "• 📊 Data Science\n"
            "• 📈 Data Analytics\n"
            "• 🐍 Python Development\n"
            "• 🌐 Web Development\n"
            "• 💻 Full Stack Development\n"
            "• 💬 Natural Language Processing\n"
            "• 🧬 Deep Learning\n"
            "• ☁️ Cloud Computing\n"
            "• 🔐 Cyber Security\n"
            "• 📱 Mobile App Development\n\n"

            "Tell me the domain you're interested in, "
            "or simply say **I want to register**. 😊"
        )

    # =========================================================================
    # INTERNSHIP DOMAIN RESPONSE
    # =========================================================================

    def internship_domain_response(
        self,
        entities
    ):

        internship = entities.get(
            "internship"
        )

        if not internship:

            internship = entities.get(
                "program"
            )

        if not internship:

            internship = self.user_data.get(
                "internship"
            )

        if internship:

            return (
                f"Great choice! 🎯\n\n"
                f"You are interested in **{internship}**.\n\n"
                "This domain can be a strong choice for building "
                "practical technical skills and real-world projects.\n\n"

                "If you'd like to apply, simply say:\n"
                "**I want to register** 🚀"
            )

        return self.internship_information()

    # =========================================================================
    # ELIGIBILITY
    # =========================================================================

    def eligibility_response(self):

        return (
            "🎓 **Internship Eligibility**\n\n"

            "Eligibility can depend on the specific internship "
            "program and its requirements.\n\n"

            "Generally, students and recent graduates from relevant "
            "technical or non-technical backgrounds may be eligible "
            "depending on the selected program.\n\n"

            "Tell me your course, skills, and preferred internship "
            "domain, and I can guide you further. 😊"
        )

    # =========================================================================
    # CERTIFICATE INFORMATION
    # =========================================================================

    def certificate_response(self):

        return (
            "📜 **Certificate Information**\n\n"

            "Certificate availability and eligibility depend on the "
            "specific internship program and completion requirements.\n\n"

            "Students generally need to complete the required "
            "internship activities and submission requirements before "
            "certificate processing.\n\n"

            "Tell me which internship program you're asking about, "
            "and I'll guide you further. 😊"
        )

    # =========================================================================
    # SKILLS RESPONSE
    # =========================================================================

    def skills_response(
        self,
        entities
    ):

        skills = entities.get(
            "skills"
        )

        if skills:

            if isinstance(
                skills,
                list
            ):

                skill_text = ", ".join(
                    skills
                )

            else:

                skill_text = str(
                    skills
                )

            return (
                "I detected these skills in your profile:\n\n"
                f"💻 **{skill_text}**\n\n"

                "These skills can be useful for several internship "
                "domains. If you tell me your preferred internship "
                "domain, I can suggest a suitable direction. 🎯"
            )

        return (
            "💻 **Skills depend on the internship domain.**\n\n"

            "For example:\n\n"

            "• AI / ML → Python, Machine Learning, NumPy, pandas\n"
            "• Data Science → Python, pandas, SQL, visualization\n"
            "• Web Development → HTML, CSS, JavaScript\n"
            "• Backend → Python, APIs, databases\n\n"

            "Tell me your preferred domain for more specific guidance."
        )

    # =========================================================================
    # APPLICATION STATUS
    # =========================================================================

    def application_status(self):

        if not self.user_data:

            return (
                "📋 I don't have any registration information "
                "from this conversation yet.\n\n"

                "If you'd like to register, say:\n"
                "**I want to register** 🚀"
            )

        collected = []

        field_names = {
            "full_name": "Name",
            "email": "Email",
            "phone": "Phone",
            "college": "College",
            "course": "Course",
            "program": "Internship Program",
            "skills": "Skills"
        }

        for key, label in field_names.items():

            if key in self.user_data:

                value = self.user_data[key]

                if key == "skills" and isinstance(
                    value,
                    list
                ):

                    value = (
                        ", ".join(value)
                        if value
                        else "Not provided"
                    )

                collected.append(
                    f"• **{label}:** {value}"
                )

        return (
            "📋 **Your Current Application Information**\n\n"
            + "\n".join(collected)
            + "\n\n"
            "You can continue your registration by providing "
            "the remaining information."
        )

    # =========================================================================
    # HELP
    # =========================================================================

    def help_response(self):

        return (
            "🤖 **I'm SmartEnrollAI, your internship support assistant.**\n\n"

            "You can ask me things like:\n\n"

            "🔹 \"What internships are available?\"\n"
            "🔹 \"Am I eligible for an internship?\"\n"
            "🔹 \"What skills are required?\"\n"
            "🔹 \"How do I register?\"\n"
            "🔹 \"Tell me about certificates.\"\n"
            "🔹 \"I want a Data Science internship.\"\n"
            "🔹 \"Show my application status.\"\n\n"

            "Or simply type:\n"
            "**I want to register** 🚀"
        )

    # =========================================================================
    # UNKNOWN RESPONSE
    # =========================================================================

    def unknown_response(self):

        return (
            "I'm not completely sure I understood your request. 🤔\n\n"

            "I can help you with:\n\n"

            "• 🎯 Internship opportunities\n"
            "• 📝 Registration\n"
            "• 🎓 Eligibility\n"
            "• 💼 Internship domains\n"
            "• 💻 Required skills\n"
            "• 📜 Certificates\n"
            "• 📋 Application status\n\n"

            "Try asking your question in a different way, "
            "or type **I want to register** to begin. 😊"
        )

    # =========================================================================
    # REGISTRATION SUMMARY
    # =========================================================================

    def registration_summary(self):
        """
        Backward-compatible summary method.

        If older modules call this method, it returns the
        current collected registration information.
        """

        skills = self.user_data.get(
            "skills",
            []
        )

        if isinstance(
            skills,
            list
        ):

            skill_text = (
                ", ".join(skills)
                if skills
                else "Not provided"
            )

        else:

            skill_text = str(
                skills
            )

        return (
            "📋 **Registration Information**\n\n"

            f"👤 Name: "
            f"{self.user_data.get('full_name', 'Not provided')}\n\n"

            f"📧 Email: "
            f"{self.user_data.get('email', 'Not provided')}\n\n"

            f"📱 Phone: "
            f"{self.user_data.get('phone', 'Not provided')}\n\n"

            f"🎓 College: "
            f"{self.user_data.get('college', 'Not provided')}\n\n"

            f"📚 Course: "
            f"{self.user_data.get('course', 'Not provided')}\n\n"

            f"💼 Program: "
            f"{self.user_data.get('program', 'Not provided')}\n\n"

            f"💻 Skills: "
            f"{skill_text}"
        )

    # =========================================================================
    # GET USER DATA
    # =========================================================================

    def get_user_data(self):

        return self.user_data.copy()

    # =========================================================================
    # GET CURRENT STATE
    # =========================================================================

    def get_current_state(self):

        return self.current_state

    # =========================================================================
    # RESET CONVERSATION
    # =========================================================================

    def reset(self):
        """
        Completely reset conversation.
        """

        self.user_data = {}

        self.current_state = "start"

        self.registration_active = False

        self.conversation_history = []

        logger.info(
            "SmartEnrollAI conversation reset."
        )


# ==============================================================================
# DEVELOPMENT TEST
# ==============================================================================

if __name__ == "__main__":

    dialog_manager = DialogManager()

    print()
    print("=" * 70)
    print("                    SmartEnrollAI")
    print("                 DIALOG MANAGER TEST")
    print("=" * 70)

    test_steps = [

        (
            "I want to register",
            "register",
            {}
        ),

        (
            "Himanshu Chavda",
            "unknown",
            {}
        ),

        (
            "himanshu@example.com",
            "unknown",
            {}
        ),

        (
            "9876543210",
            "unknown",
            {}
        ),

        (
            "merchant engineering college",
            "eligibility",
            {}
        ),

        (
            "Computer Engineering",
            "unknown",
            {}
        ),

        (
            "Artificial Intelligence",
            "unknown",
            {}
        ),

        (
            "Python, Machine Learning, SQL",
            "unknown",
            {}
        ),

        (
            "yes",
            "yes",
            {}
        )
    ]

    for user_message, intent, entities in test_steps:

        print()
        print("-" * 70)

        print(
            f"STATE   : "
            f"{dialog_manager.get_current_state()}"
        )

        print(
            f"INTENT  : "
            f"{intent}"
        )

        print(
            f"ENTITIES: "
            f"{entities}"
        )

        response = dialog_manager.handle_message(
            intent=intent,
            entities=entities,
            user_message = user_message
        )

        print()
        print("BOT:")
        print(response)

    print()
    print("=" * 70)