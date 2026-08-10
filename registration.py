"""
==============================================================================
                            SmartEnrollAI
                     Registration Management Module
------------------------------------------------------------------------------

Project      : SmartEnrollAI
Task ID      : AI-SS-001
Module       : Registration Management
Version      : 1.0.0

Description
-----------
Business logic layer for student internship registration.

Responsibilities
----------------
- Validate registration data
- Normalize student information
- Check duplicate registration emails
- Generate unique registration IDs
- Create registration records
- Save registration records through JSONManager
- Retrieve registrations
- Search registrations
- Update registration records
- Update registration status
- Generate registration statistics
- Support admin dashboard analytics

Storage
-------
No traditional database is used.

All registration records are stored in:

    data/registrations.json

Architecture
------------

    Chatbot / Dialog Manager
              ↓
       RegistrationManager
              ↓
          JSONManager
              ↓
      registrations.json

Important
---------
RegistrationManager handles BUSINESS LOGIC.

JSONManager handles FILE STORAGE.

==============================================================================
"""

from datetime import datetime
import re
from typing import Any, Dict, List, Optional

import config
from json_manager import JSONManager


class RegistrationManager:
    """
    Service layer responsible for internship registration operations.

    This class sits between the chatbot/dialog management system
    and the JSON storage layer.
    """

    # ======================================================================
    # INITIALIZATION
    # ======================================================================

    def __init__(self):
        """
        Initialize RegistrationManager.

        Ensures that the registrations JSON file exists.
        """

        self.file_path = config.REGISTRATIONS_FILE

        JSONManager.ensure_file_exists(
            self.file_path
        )

    # ======================================================================
    # NORMALIZATION
    # ======================================================================

    @staticmethod
    def normalize_email(email: Any) -> str:
        """
        Normalize an email address.

        Example
        -------
        HIMANSHU@GMAIL.COM

        becomes

        himanshu@gmail.com
        """

        return str(
            email or ""
        ).strip().lower()

    # ----------------------------------------------------------------------

    @staticmethod
    def normalize_name(name: Any) -> str:
        """
        Normalize a student's full name.

        Removes unnecessary spaces and applies title formatting.

        Example
        -------
        "  himanshu   chavda  "

        becomes

        "Himanshu Chavda"
        """

        name = str(
            name or ""
        ).strip()

        name = " ".join(
            name.split()
        )

        return name.title()

    # ----------------------------------------------------------------------

    @staticmethod
    def normalize_phone(phone: Any) -> str:
        """
        Normalize a phone number.

        Only numeric characters are retained.

        Example
        -------
        "+91 98765-43210"

        becomes

        "919876543210"
        """

        return re.sub(
            r"\D",
            "",
            str(phone or "")
        )

    # ----------------------------------------------------------------------

    @staticmethod
    def normalize_text(value: Any) -> str:
        """
        Normalize normal text fields such as:

        - College
        - Course
        - Program
        """

        return " ".join(
            str(value or "").strip().split()
        )

    # ----------------------------------------------------------------------

    @staticmethod
    def normalize_skills(value: Any) -> List[str]:
        """
        Normalize skills into a clean list.

        Supported input:

        1. List

            [
                "Python",
                "Machine Learning"
            ]

        2. Comma-separated string

            "Python, Machine Learning, SQL"

        Returns
        -------
        List[str]
        """

        if value is None:
            return []

        # --------------------------------------------------------------
        # Already a list
        # --------------------------------------------------------------

        if isinstance(value, list):

            cleaned_skills = []

            for skill in value:

                skill = str(
                    skill
                ).strip()

                if skill:
                    cleaned_skills.append(
                        skill
                    )

            return cleaned_skills

        # --------------------------------------------------------------
        # Comma-separated string
        # --------------------------------------------------------------

        if isinstance(value, str):

            return [
                skill.strip()
                for skill in value.split(",")
                if skill.strip()
            ]

        return []

    # ======================================================================
    # VALIDATION
    # ======================================================================

    def validate_registration_data(
        self,
        student_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate required registration information.

        Validation includes:

        - Data type
        - Required fields
        - Name format
        - Email format
        - Phone length

        Returns
        -------
        dict

            {
                "success": True,
                "message": "...",
                "missing_fields": [],
                "errors": []
            }
        """

        # --------------------------------------------------------------
        # Check dictionary
        # --------------------------------------------------------------

        if not isinstance(
            student_data,
            dict
        ):

            return {
                "success": False,
                "message": "Invalid registration data.",
                "missing_fields": [],
                "errors": [
                    "Registration data must be a dictionary."
                ]
            }

        missing_fields = []
        errors = []

        # --------------------------------------------------------------
        # Required fields
        # --------------------------------------------------------------

        for field in config.REQUIRED_REGISTRATION_FIELDS:

            value = student_data.get(
                field
            )

            if value is None:

                missing_fields.append(
                    field
                )

                continue

            if isinstance(
                value,
                str
            ) and not value.strip():

                missing_fields.append(
                    field
                )

        # --------------------------------------------------------------
        # Stop if required fields are missing
        # --------------------------------------------------------------

        if missing_fields:

            return {
                "success": False,
                "message": (
                    "Please provide all required "
                    "registration information."
                ),
                "missing_fields": missing_fields,
                "errors": []
            }

        # --------------------------------------------------------------
        # Normalize temporary values
        # --------------------------------------------------------------

        full_name = self.normalize_name(
            student_data.get(
                "full_name"
            )
        )

        email = self.normalize_email(
            student_data.get(
                "email"
            )
        )

        phone = self.normalize_phone(
            student_data.get(
                "phone"
            )
        )

        # --------------------------------------------------------------
        # Name validation
        # --------------------------------------------------------------

        if len(full_name) > config.MAX_NAME_LENGTH:

            errors.append(
                f"Name cannot exceed "
                f"{config.MAX_NAME_LENGTH} characters."
            )

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z .'-]*",
            full_name
        ):

            errors.append(
                "Please enter a valid full name."
            )

        # --------------------------------------------------------------
        # Email validation
        # --------------------------------------------------------------

        email_pattern = (
            r"^[A-Za-z0-9._%+-]+"
            r"@[A-Za-z0-9.-]+\."
            r"[A-Za-z]{2,}$"
        )

        if not re.fullmatch(
            email_pattern,
            email
        ):

            errors.append(
                "Please enter a valid email address."
            )

        # --------------------------------------------------------------
        # Phone validation
        # --------------------------------------------------------------

        if len(phone) != config.MIN_PHONE_LENGTH:

            errors.append(
                "Phone number must contain "
                f"{config.MIN_PHONE_LENGTH} digits."
            )

        # --------------------------------------------------------------
        # Return validation result
        # --------------------------------------------------------------

        if errors:

            return {
                "success": False,
                "message": (
                    "Please correct the registration "
                    "information."
                ),
                "missing_fields": [],
                "errors": errors
            }

        return {
            "success": True,
            "message": "Registration data is valid.",
            "missing_fields": [],
            "errors": []
        }

    # ======================================================================
    # REGISTRATION ID
    # ======================================================================

    def generate_registration_id(self) -> str:
        """
        Generate the next unique registration ID.

        Example:

            SEA-00001
            SEA-00002
            SEA-00003

        The prefix and padding are controlled by config.py.

        This method checks the highest existing registration number
        instead of relying on the total record count.
        """

        registrations = (
            self.get_all_registrations()
        )

        highest_number = 0

        prefix = (
            f"{config.REGISTRATION_PREFIX}-"
        )

        for registration in registrations:

            registration_id = str(
                registration.get(
                    "registration_id",
                    ""
                )
            ).strip()

            if not registration_id.startswith(
                prefix
            ):
                continue

            numeric_part = registration_id[
                len(prefix):
            ]

            if numeric_part.isdigit():

                number = int(
                    numeric_part
                )

                if number > highest_number:

                    highest_number = number

        next_number = (
            highest_number + 1
        )

        return (
            f"{prefix}"
            f"{next_number:0{config.REGISTRATION_PADDING}d}"
        )

    # ======================================================================
    # DUPLICATE EMAIL
    # ======================================================================

    def is_email_registered(
        self,
        email: str
    ) -> bool:
        """
        Check whether an email is already registered.

        Returns
        -------
        bool
        """

        normalized_email = (
            self.normalize_email(
                email
            )
        )

        if not normalized_email:
            return False

        existing_registration = (
            JSONManager.find_registration_by_email(
                normalized_email
            )
        )

        return (
            existing_registration
            is not None
        )

    # ======================================================================
    # CREATE REGISTRATION
    # ======================================================================

    def create_registration(
        self,
        student_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a complete internship registration.

        Workflow
        --------

            Student Data
                  ↓
            Validation
                  ↓
            Normalization
                  ↓
            Duplicate Check
                  ↓
            Registration ID
                  ↓
            Timestamp
                  ↓
            Save JSON
                  ↓
            Success Response

        Returns
        -------
        dict
            Structured registration result.
        """

        # --------------------------------------------------------------
        # Validate input type
        # --------------------------------------------------------------

        if not isinstance(
            student_data,
            dict
        ):

            return {
                "success": False,
                "message": (
                    "Invalid registration data."
                ),
                "registration": None
            }

        # --------------------------------------------------------------
        # Validate registration
        # --------------------------------------------------------------

        validation_result = (
            self.validate_registration_data(
                student_data
            )
        )

        if not validation_result["success"]:

            return {
                "success": False,
                "message": validation_result[
                    "message"
                ],
                "missing_fields": validation_result[
                    "missing_fields"
                ],
                "errors": validation_result[
                    "errors"
                ],
                "registration": None
            }

        # --------------------------------------------------------------
        # Normalize fields
        # --------------------------------------------------------------

        full_name = self.normalize_name(
            student_data.get(
                "full_name"
            )
        )

        email = self.normalize_email(
            student_data.get(
                "email"
            )
        )

        phone = self.normalize_phone(
            student_data.get(
                "phone"
            )
        )

        college = self.normalize_text(
            student_data.get(
                "college"
            )
        )

        course = self.normalize_text(
            student_data.get(
                "course"
            )
        )

        program = self.normalize_text(
            student_data.get(
                "program"
            )
        )

        skills = self.normalize_skills(
            student_data.get(
                "skills",
                []
            )
        )

        # --------------------------------------------------------------
        # Duplicate email check
        # --------------------------------------------------------------

        existing_registration = (
            JSONManager.find_registration_by_email(
                email
            )
        )

        if existing_registration is not None:

            return {
                "success": False,
                "message": (
                    "This email address is already "
                    "registered for the internship."
                ),
                "registration": (
                    existing_registration
                )
            }

        # --------------------------------------------------------------
        # Generate registration ID
        # --------------------------------------------------------------

        registration_id = (
            self.generate_registration_id()
        )

        # --------------------------------------------------------------
        # Generate timestamp
        # --------------------------------------------------------------

        created_at = datetime.now().strftime(
            config.REGISTRATION_DATE_FORMAT
        )

        # --------------------------------------------------------------
        # Create registration record
        # --------------------------------------------------------------

        registration = {

            "registration_id": registration_id,

            "full_name": full_name,

            "email": email,

            "phone": phone,

            "college": college,

            "course": course,

            "program": program,

            "skills": skills,

            "status": (
                config.DEFAULT_REGISTRATION_STATUS
            ),

            "created_at": created_at
        }

        # --------------------------------------------------------------
        # Save registration
        # --------------------------------------------------------------

        saved_registration = (
            JSONManager.add_registration(
                registration
            )
        )

        # --------------------------------------------------------------
        # Success response
        # --------------------------------------------------------------

        return {

            "success": True,

            "message": (
                "Registration completed successfully."
            ),

            "registration": saved_registration
        }

    # ======================================================================
    # BACKWARD COMPATIBILITY
    # ======================================================================

    def save_registration(
        self,
        user_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Compatibility wrapper for older modules.

        Any module using:

            save_registration()

        will continue working.
        """

        return self.create_registration(
            user_data
        )

    # ======================================================================
    # GET ALL REGISTRATIONS
    # ======================================================================

    def get_all_registrations(self) -> List[Dict]:
        """
        Return all registration records.

        Used by:

        - Admin dashboard
        - Analytics
        - Export system
        - Registration management
        """

        return (
            JSONManager.get_all_registrations()
        )

    # ======================================================================
    # GET REGISTRATION BY ID
    # ======================================================================

    def get_registration_by_id(
        self,
        registration_id: str
    ) -> Optional[Dict]:
        """
        Find registration by registration ID.

        Example:

            SEA-00001
        """

        return (
            JSONManager.find_registration_by_id(
                registration_id
            )
        )

    # ======================================================================
    # GET REGISTRATION BY EMAIL
    # ======================================================================

    def get_registration_by_email(
        self,
        email: str
    ) -> Optional[Dict]:
        """
        Find registration using email address.
        """

        normalized_email = (
            self.normalize_email(
                email
            )
        )

        return (
            JSONManager.find_registration_by_email(
                normalized_email
            )
        )

    # ======================================================================
    # UPDATE REGISTRATION
    # ======================================================================

    def update_registration(
        self,
        registration_id: str,
        updated_data: Dict[str, Any]
    ) -> bool:
        """
        Update an existing registration.

        Returns
        -------
        bool
            True when successfully updated.
        """

        if not isinstance(
            updated_data,
            dict
        ):

            return False

        return (
            JSONManager.update_registration(
                registration_id,
                updated_data
            )
        )

    # ======================================================================
    # UPDATE REGISTRATION STATUS
    # ======================================================================

    def update_registration_status(
        self,
        registration_id: str,
        status: str
    ) -> Dict[str, Any]:
        """
        Safely update registration status.

        Supported statuses are defined in config.py.
        """

        status = str(
            status or ""
        ).strip()

        allowed_statuses = {

            config.DEFAULT_REGISTRATION_STATUS,

            config.REGISTRATION_STATUS_PENDING,

            config.REGISTRATION_STATUS_COMPLETED,

            config.REGISTRATION_STATUS_CANCELLED
        }

        if status not in allowed_statuses:

            return {
                "success": False,
                "message": (
                    "Invalid registration status."
                )
            }

        updated = (
            self.update_registration(
                registration_id,
                {
                    "status": status
                }
            )
        )

        if not updated:

            return {
                "success": False,
                "message": (
                    "Registration not found."
                )
            }

        return {
            "success": True,
            "message": (
                "Registration status updated successfully."
            )
        }

    # ======================================================================
    # TOTAL REGISTRATIONS
    # ======================================================================

    def total_registrations(self) -> int:
        """
        Return total number of registrations.
        """

        return len(
            self.get_all_registrations()
        )

    # ======================================================================
    # COUNT BY STATUS
    # ======================================================================

    def count_by_status(
        self,
        status: str
    ) -> int:
        """
        Count registrations by status.
        """

        registrations = (
            self.get_all_registrations()
        )

        target_status = str(
            status or ""
        ).strip().lower()

        return sum(

            1

            for registration in registrations

            if str(
                registration.get(
                    "status",
                    ""
                )
            ).strip().lower()
            == target_status
        )

    # ======================================================================
    # COMPLETED REGISTRATIONS
    # ======================================================================

    def completed_registrations(self) -> int:
        """
        Return number of completed registrations.
        """

        return self.count_by_status(
            config.REGISTRATION_STATUS_COMPLETED
        )

    # ======================================================================
    # PENDING REGISTRATIONS
    # ======================================================================

    def pending_registrations(self) -> int:
        """
        Return number of pending registrations.
        """

        return self.count_by_status(
            config.REGISTRATION_STATUS_PENDING
        )

    # ======================================================================
    # CANCELLED REGISTRATIONS
    # ======================================================================

    def cancelled_registrations(self) -> int:
        """
        Return number of cancelled registrations.
        """

        return self.count_by_status(
            config.REGISTRATION_STATUS_CANCELLED
        )

    # ======================================================================
    # REGISTERED REGISTRATIONS
    # ======================================================================

    def registered_registrations(self) -> int:
        """
        Return number of registrations with default
        Registered status.
        """

        return self.count_by_status(
            config.DEFAULT_REGISTRATION_STATUS
        )

    # ======================================================================
    # REGISTRATION STATISTICS
    # ======================================================================

    def get_registration_statistics(
        self
    ) -> Dict[str, int]:
        """
        Return KPI statistics for the admin dashboard.

        Example
        -------

        {
            "total_registrations": 25,
            "registered": 20,
            "pending": 2,
            "completed": 2,
            "cancelled": 1
        }
        """

        return {

            "total_registrations":
                self.total_registrations(),

            "registered":
                self.registered_registrations(),

            "pending":
                self.pending_registrations(),

            "completed":
                self.completed_registrations(),

            "cancelled":
                self.cancelled_registrations()
        }

    # ======================================================================
    # PROGRAM STATISTICS
    # ======================================================================

    def registrations_by_program(
        self
    ) -> Dict[str, int]:
        """
        Return registration counts grouped by program.

        Example
        -------

        {
            "Data Science": 10,
            "Machine Learning": 8,
            "Artificial Intelligence": 7
        }
        """

        registrations = (
            self.get_all_registrations()
        )

        program_counts = {}

        for registration in registrations:

            program = str(
                registration.get(
                    "program",
                    "Unknown"
                )
            ).strip()

            if not program:
                program = "Unknown"

            program_counts[program] = (
                program_counts.get(
                    program,
                    0
                ) + 1
            )

        return program_counts

    # ======================================================================
    # COLLEGE STATISTICS
    # ======================================================================

    def registrations_by_college(
        self
    ) -> Dict[str, int]:
        """
        Return registration counts grouped by college.
        """

        registrations = (
            self.get_all_registrations()
        )

        college_counts = {}

        for registration in registrations:

            college = str(
                registration.get(
                    "college",
                    "Unknown"
                )
            ).strip()

            if not college:
                college = "Unknown"

            college_counts[college] = (
                college_counts.get(
                    college,
                    0
                ) + 1
            )

        return college_counts


# ==============================================================================
# DEVELOPMENT TEST
# ==============================================================================

if __name__ == "__main__":

    registration_manager = (
        RegistrationManager()
    )

    student = {

        "full_name":
            "Himanshu Chavda",

        "email":
            "himanshu@example.com",

        "phone":
            "9876543210",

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

    result = (
        registration_manager.create_registration(
            student
        )
    )

    print()
    print("=" * 70)
    print("              SmartEnrollAI")
    print("             REGISTRATION TEST")
    print("=" * 70)

    print(
        f"Success : {result['success']}"
    )

    print(
        f"Message : {result['message']}"
    )

    if result.get("registration"):

        registration = (
            result["registration"]
        )

        print("-" * 70)

        print(
            f"Registration ID : "
            f"{registration.get('registration_id')}"
        )

        print(
            f"Name            : "
            f"{registration.get('full_name')}"
        )

        print(
            f"Email           : "
            f"{registration.get('email')}"
        )

        print(
            f"Phone           : "
            f"{registration.get('phone')}"
        )

        print(
            f"College         : "
            f"{registration.get('college')}"
        )

        print(
            f"Course          : "
            f"{registration.get('course')}"
        )

        print(
            f"Program         : "
            f"{registration.get('program')}"
        )

        print(
            f"Skills          : "
            f"{', '.join(registration.get('skills', []))}"
        )

        print(
            f"Status          : "
            f"{registration.get('status')}"
        )

        print(
            f"Created At      : "
            f"{registration.get('created_at')}"
        )

    print("=" * 70)