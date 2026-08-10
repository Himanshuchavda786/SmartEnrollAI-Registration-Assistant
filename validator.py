"""
==============================================================================
                            SmartEnrollAI
                         Input Validation Module
------------------------------------------------------------------------------
Project     : SmartEnrollAI
Task ID     : AI-SS-001
Module      : Validation
Version     : 1.0.0

Description
-----------
Centralized reusable validation utilities for SmartEnrollAI.

Responsibilities
----------------
- Validate names
- Validate usernames
- Validate email addresses
- Validate phone numbers
- Validate passwords
- Validate required fields
- Validate registration text fields
- Validate internship programs
- Validate registration status

This module is designed to be reusable across:

    auth.py
    dialog_manager.py
    chatbot.py
    registration.py
    Flask routes
    Admin dashboard forms

Important
---------
This file performs FIELD-LEVEL validation.

RegistrationManager remains responsible for complete
REGISTRATION BUSINESS VALIDATION.

==============================================================================
"""

import re
from typing import Any, Optional, Tuple

import config


class Validator:
    """
    Centralized input validation helper class.

    All methods return:

        (success, message)

    Example:

        is_valid, message = Validator.validate_email(
            "user@example.com"
        )
    """

    # ======================================================================
    # REQUIRED FIELD VALIDATION
    # ======================================================================

    @staticmethod
    def validate_required(
        value: Any,
        field_name: str
    ) -> Tuple[bool, str]:
        """
        Validate whether a required field contains a value.

        Parameters
        ----------
        value : Any
            Value to validate.

        field_name : str
            Human-readable field name.

        Returns
        -------
        Tuple[bool, str]
            Validation result and message.
        """

        if value is None:

            return (
                False,
                f"{field_name} is required."
            )

        if not str(value).strip():

            return (
                False,
                f"{field_name} is required."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # NAME VALIDATION
    # ======================================================================

    @staticmethod
    def validate_name(
        name: Optional[str]
    ) -> Tuple[bool, str]:
        """
        Validate full name.

        Rules
        -----
        - Required
        - Minimum 3 characters
        - Maximum configured length
        - Letters
        - Spaces
        - Apostrophes
        - Hyphens
        - Periods

        Examples
        --------
        Valid:

            Himanshu Chavda
            John D. Smith
            Mary-Jane
            O'Connor
        """

        name = str(
            name or ""
        ).strip()

        # --------------------------------------------------------------
        # Required
        # --------------------------------------------------------------

        if not name:

            return (
                False,
                "Full name is required."
            )

        # --------------------------------------------------------------
        # Minimum length
        # --------------------------------------------------------------

        if len(name) < 3:

            return (
                False,
                "Full name must contain at least 3 characters."
            )

        # --------------------------------------------------------------
        # Maximum length
        # --------------------------------------------------------------

        max_length = getattr(
            config,
            "MAX_NAME_LENGTH",
            50
        )

        if len(name) > max_length:

            return (
                False,
                f"Full name cannot exceed "
                f"{max_length} characters."
            )

        # --------------------------------------------------------------
        # Format
        # --------------------------------------------------------------

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z .'-]*",
            name
        ):

            return (
                False,
                "Full name should contain valid alphabetic characters."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # USERNAME VALIDATION
    # ======================================================================

    @staticmethod
    def validate_username(
        username: Optional[str]
    ) -> Tuple[bool, str]:
        """
        Validate username.

        Rules
        -----
        - Required
        - Configured minimum length
        - Configured maximum length
        - Letters
        - Numbers
        - Underscore
        """

        username = str(
            username or ""
        ).strip()

        if not username:

            return (
                False,
                "Username is required."
            )

        min_length = getattr(
            config,
            "MIN_USERNAME_LENGTH",
            4
        )

        max_length = getattr(
            config,
            "MAX_USERNAME_LENGTH",
            20
        )

        pattern = (
            rf"^[A-Za-z0-9_]{{"
            rf"{min_length},{max_length}"
            rf"}}$"
        )

        if not re.fullmatch(
            pattern,
            username
        ):

            return (
                False,
                f"Username must contain "
                f"{min_length}-{max_length} letters, "
                f"numbers or underscores."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # EMAIL VALIDATION
    # ======================================================================

    @staticmethod
    def validate_email(
        email: Optional[str]
    ) -> Tuple[bool, str]:
        """
        Validate email address.
        """

        email = str(
            email or ""
        ).strip().lower()

        if not email:

            return (
                False,
                "Email address is required."
            )

        pattern = (
            r"^[A-Za-z0-9._%+-]+"
            r"@[A-Za-z0-9.-]+"
            r"\.[A-Za-z]{2,}$"
        )

        if not re.fullmatch(
            pattern,
            email
        ):

            return (
                False,
                "Please enter a valid email address."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # PHONE VALIDATION
    # ======================================================================

    @staticmethod
    def validate_phone(
        phone: Optional[str]
    ) -> Tuple[bool, str]:
        """
        Validate Indian mobile phone number.

        Rules
        -----
        - Required
        - Exactly 10 digits
        - Starts with 6, 7, 8, or 9

        Supported input examples
        ------------------------

            9876543210
            98765 43210
            98765-43210
        """

        phone = str(
            phone or ""
        ).strip()

        if not phone:

            return (
                False,
                "Phone number is required."
            )

        cleaned_phone = re.sub(
            r"\D",
            "",
            phone
        )

        if not re.fullmatch(
            r"^[6-9]\d{9}$",
            cleaned_phone
        ):

            return (
                False,
                "Enter a valid 10-digit Indian mobile number."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # PASSWORD VALIDATION
    # ======================================================================

    @staticmethod
    def validate_password(
        password: Optional[str]
    ) -> Tuple[bool, str]:
        """
        Validate password.

        Rules
        -----
        - Minimum configured length
        - Uppercase letter
        - Lowercase letter
        - Number
        - Special character
        """

        password = str(
            password or ""
        )

        min_length = getattr(
            config,
            "MIN_PASSWORD_LENGTH",
            8
        )

        if len(password) < min_length:

            return (
                False,
                f"Password must contain at least "
                f"{min_length} characters."
            )

        if not re.search(
            r"[A-Z]",
            password
        ):

            return (
                False,
                "Password must contain an uppercase letter."
            )

        if not re.search(
            r"[a-z]",
            password
        ):

            return (
                False,
                "Password must contain a lowercase letter."
            )

        if not re.search(
            r"\d",
            password
        ):

            return (
                False,
                "Password must contain a number."
            )

        if not re.search(
            r"[!@#$%^&*(),.?\":{}|<>]",
            password
        ):

            return (
                False,
                "Password must contain a special character."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # GENERIC TEXT VALIDATION
    # ======================================================================

    @staticmethod
    def validate_text(
        value: Any,
        field_name: str,
        min_length: int = 2,
        max_length: int = 100
    ) -> Tuple[bool, str]:
        """
        Validate normal text fields.

        Useful for:

            College
            Course
            Program
            Department
            Institution
        """

        value = str(
            value or ""
        ).strip()

        if not value:

            return (
                False,
                f"{field_name} is required."
            )

        if len(value) < min_length:

            return (
                False,
                f"{field_name} must contain at least "
                f"{min_length} characters."
            )

        if len(value) > max_length:

            return (
                False,
                f"{field_name} cannot exceed "
                f"{max_length} characters."
            )

        return (
            True,
            ""
        )

    # ======================================================================
    # COURSE VALIDATION
    # ======================================================================

    @staticmethod
    def validate_course(
        course: Any
    ) -> Tuple[bool, str]:
        """
        Validate student's course information.
        """

        return Validator.validate_text(
            value=course,
            field_name="Course",
            min_length=2,
            max_length=100
        )

    # ======================================================================
    # COLLEGE VALIDATION
    # ======================================================================

    @staticmethod
    def validate_college(
        college: Any
    ) -> Tuple[bool, str]:
        """
        Validate student's college information.
        """

        return Validator.validate_text(
            value=college,
            field_name="College",
            min_length=2,
            max_length=150
        )

    # ======================================================================
    # PROGRAM VALIDATION
    # ======================================================================

    @staticmethod
    def validate_program(
        program: Any
    ) -> Tuple[bool, str]:
        """
        Validate internship program.

        Program must be one of the programs configured
        in config.py.
        """

        program = str(
            program or ""
        ).strip()

        if not program:

            return (
                False,
                "Internship program is required."
            )

        available_programs = getattr(
            config,
            "AVAILABLE_PROGRAMS",
            ()
        )

        if available_programs:

            normalized_programs = {
                str(item).strip().lower()
                for item in available_programs
            }

            if program.lower() not in normalized_programs:

                return (
                    False,
                    "Please select a valid internship program."
                )

        return (
            True,
            ""
        )

    # ======================================================================
    # SKILLS VALIDATION
    # ======================================================================

    @staticmethod
    def validate_skills(
        skills: Any
    ) -> Tuple[bool, str]:
        """
        Validate optional skills input.

        Skills may be:

            - Empty
            - List of skills
            - Comma-separated string
        """

        if skills is None:

            return (
                True,
                ""
            )

        if isinstance(
            skills,
            str
        ):

            return (
                True,
                ""
            )

        if isinstance(
            skills,
            list
        ):

            for skill in skills:

                if not str(
                    skill
                ).strip():

                    return (
                        False,
                        "Skills cannot contain empty values."
                    )

            return (
                True,
                ""
            )

        return (
            False,
            "Skills must be provided as text or a list."
        )

    # ======================================================================
    # REGISTRATION STATUS VALIDATION
    # ======================================================================

    @staticmethod
    def validate_registration_status(
        status: Any
    ) -> Tuple[bool, str]:
        """
        Validate registration status using the statuses
        defined in config.py.
        """

        status = str(
            status or ""
        ).strip()

        allowed_statuses = {

            config.DEFAULT_REGISTRATION_STATUS.lower(),

            config.REGISTRATION_STATUS_PENDING.lower(),

            config.REGISTRATION_STATUS_COMPLETED.lower(),

            config.REGISTRATION_STATUS_CANCELLED.lower()
        }

        if status.lower() not in allowed_statuses:

            return (
                False,
                "Please provide a valid registration status."
            )

        return (
            True,
            ""
        )


# ==============================================================================
# DEVELOPMENT TEST
# ==============================================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("                SmartEnrollAI")
    print("               VALIDATOR TEST")
    print("=" * 70)

    test_data = {

        "name":
            "Himanshu Chavda",

        "username":
            "himanshu_chavda",

        "email":
            "himanshu@example.com",

        "phone":
            "9876543210",

        "password":
            "SmartEnroll@123",

        "college":
            "ABC Engineering College",

        "course":
            "Computer Engineering",

        "program":
            "Artificial Intelligence",

        "skills": [
            "Python",
            "Machine Learning",
            "SQL"
        ]
    }

    tests = [

        (
            "Full Name",
            Validator.validate_name(
                test_data["name"]
            )
        ),

        (
            "Username",
            Validator.validate_username(
                test_data["username"]
            )
        ),

        (
            "Email",
            Validator.validate_email(
                test_data["email"]
            )
        ),

        (
            "Phone",
            Validator.validate_phone(
                test_data["phone"]
            )
        ),

        (
            "Password",
            Validator.validate_password(
                test_data["password"]
            )
        ),

        (
            "College",
            Validator.validate_college(
                test_data["college"]
            )
        ),

        (
            "Course",
            Validator.validate_course(
                test_data["course"]
            )
        ),

        (
            "Program",
            Validator.validate_program(
                test_data["program"]
            )
        ),

        (
            "Skills",
            Validator.validate_skills(
                test_data["skills"]
            )
        )
    ]

    for field_name, result in tests:

        is_valid, message = result

        status = (
            "VALID"
            if is_valid
            else "INVALID"
        )

        print(
            f"{field_name:<15} : "
            f"{status}"
        )

        if message:

            print(
                f"Message         : "
                f"{message}"
            )

    print("=" * 70)