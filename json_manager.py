"""
==========================================================
 SmartEnrollAI
 JSON Data Manager
----------------------------------------------------------
 Handles all JSON file operations for the application.

 Responsibilities:
 - Create JSON files
 - Read JSON data
 - Write JSON data
 - Add User
 - Find User
 - Update User
 - Find User by Email
 - Add Registration
 - Find Registration
 - Update Registration
 - Check Duplicate Registration Email
 - Generic Record Operations
==========================================================
"""

import json
import os
from typing import List, Dict, Optional, Any

import config


class JSONManager:
    """
    Handles all JSON file operations for SmartEnrollAI.

    Since this project does not use a traditional database,
    JSON files act as the application's lightweight data storage.
    """

    # ======================================================
    # CORE JSON OPERATIONS
    # ======================================================

    @staticmethod
    def ensure_file_exists(file_path):
        """
        Create the JSON file and its parent directory
        if they do not already exist.

        Parameters
        ----------
        file_path :
            Path to the JSON file.
        """

        directory = os.path.dirname(str(file_path))

        if directory:
            os.makedirs(directory, exist_ok=True)

        if not os.path.exists(file_path):

            with open(
                file_path,
                "w",
                encoding=config.FILE_ENCODING
            ) as file:

                json.dump(
                    [],
                    file,
                    indent=4,
                    ensure_ascii=False
                )

    # ======================================================

    @staticmethod
    def read_json(file_path) -> List[Dict]:
        """
        Read and return JSON data from a file.

        Parameters
        ----------
        file_path :
            Path to the JSON file.

        Returns
        -------
        List[Dict]
            JSON records as a list.
        """

        JSONManager.ensure_file_exists(file_path)

        try:

            with open(
                file_path,
                "r",
                encoding=config.FILE_ENCODING
            ) as file:

                data = json.load(file)

                if isinstance(data, list):
                    return data

                return []

        except json.JSONDecodeError:

            return []

    # ======================================================

    @staticmethod
    def write_json(file_path, data: List[Dict]) -> None:
        """
        Write JSON data to a file.

        Parameters
        ----------
        file_path :
            Path to the JSON file.

        data : List[Dict]
            Data to be saved.
        """

        JSONManager.ensure_file_exists(file_path)

        with open(
            file_path,
            "w",
            encoding=config.FILE_ENCODING
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

    # ======================================================

    @staticmethod
    def add_record(
        file_path,
        record: Dict
    ) -> Dict:
        """
        Add a new record to any JSON file.

        Parameters
        ----------
        file_path :
            Path to the JSON file.

        record : Dict
            Record to add.

        Returns
        -------
        Dict
            The saved record.
        """

        records = JSONManager.read_json(file_path)

        records.append(record)

        JSONManager.write_json(
            file_path,
            records
        )

        return record

    # ======================================================

    @staticmethod
    def find_by_field(
        file_path,
        field_name: str,
        field_value: Any
    ) -> Optional[Dict]:
        """
        Find the first record matching a field value.

        Matching is case-insensitive for string values.

        Parameters
        ----------
        file_path :
            Path to the JSON file.

        field_name : str
            Field name to search.

        field_value : Any
            Value to match.

        Returns
        -------
        Optional[Dict]
            Matching record or None.
        """

        records = JSONManager.read_json(file_path)

        search_value = str(field_value).strip().lower()

        for record in records:

            record_value = str(
                record.get(field_name, "")
            ).strip().lower()

            if record_value == search_value:
                return record

        return None

    # ======================================================

    @staticmethod
    def update_record(
        file_path,
        field_name: str,
        field_value: Any,
        updated_data: Dict
    ) -> bool:
        """
        Update the first record matching a field value.

        Parameters
        ----------
        file_path :
            Path to the JSON file.

        field_name : str
            Field used to find the record.

        field_value : Any
            Value to search for.

        updated_data : Dict
            Data to update.

        Returns
        -------
        bool
            True if updated successfully,
            False if no matching record was found.
        """

        records = JSONManager.read_json(file_path)

        search_value = str(field_value).strip().lower()

        for index, record in enumerate(records):

            record_value = str(
                record.get(field_name, "")
            ).strip().lower()

            if record_value == search_value:

                records[index].update(updated_data)

                JSONManager.write_json(
                    file_path,
                    records
                )

                return True

        return False

    # ======================================================
    # USER OPERATIONS
    # ======================================================

    @staticmethod
    def add_user(user_data: Dict) -> Dict:
        """
        Save a new user.

        Parameters
        ----------
        user_data : Dict
            User information.

        Returns
        -------
        Dict
            Saved user data.
        """

        return JSONManager.add_record(
            config.USERS_FILE,
            user_data
        )

    # ======================================================

    @staticmethod
    def find_user(username: str) -> Optional[Dict]:
        """
        Find a user by username.

        Parameters
        ----------
        username : str
            Username to search.

        Returns
        -------
        Optional[Dict]
            User data or None.
        """

        return JSONManager.find_by_field(
            config.USERS_FILE,
            "username",
            username
        )

    # ======================================================

    @staticmethod
    def find_user_by_email(
        email: str
    ) -> Optional[Dict]:
        """
        Find a user by email address.

        Parameters
        ----------
        email : str
            Email address to search.

        Returns
        -------
        Optional[Dict]
            User data or None.
        """

        return JSONManager.find_by_field(
            config.USERS_FILE,
            "email",
            email
        )

    # ======================================================

    @staticmethod
    def update_user(
        username: str,
        updated_data: Dict
    ) -> bool:
        """
        Update an existing user.

        Parameters
        ----------
        username : str
            Username of the user to update.

        updated_data : Dict
            Fields to update.

        Returns
        -------
        bool
            True if updated successfully,
            False if user not found.
        """

        return JSONManager.update_record(
            config.USERS_FILE,
            "username",
            username,
            updated_data
        )

    # ======================================================
    # REGISTRATION OPERATIONS
    # ======================================================

    @staticmethod
    def add_registration(
        registration_data: Dict
    ) -> Dict:
        """
        Save internship registration details.

        Parameters
        ----------
        registration_data : Dict
            Registration information.

        Returns
        -------
        Dict
            Saved registration data.
        """

        return JSONManager.add_record(
            config.REGISTRATIONS_FILE,
            registration_data
        )

    # ======================================================

    @staticmethod
    def get_all_registrations() -> List[Dict]:
        """
        Return all internship registrations.

        Returns
        -------
        List[Dict]
            All registration records.
        """

        return JSONManager.read_json(
            config.REGISTRATIONS_FILE
        )

    # ======================================================

    @staticmethod
    def find_registration_by_id(
        registration_id: str
    ) -> Optional[Dict]:
        """
        Find a registration using its registration ID.

        Example:
            SEA-00001

        Returns
        -------
        Optional[Dict]
            Registration data or None.
        """

        return JSONManager.find_by_field(
            config.REGISTRATIONS_FILE,
            "registration_id",
            registration_id
        )

    # ======================================================

    @staticmethod
    def find_registration_by_email(
        email: str
    ) -> Optional[Dict]:
        """
        Find an internship registration by email.

        Returns
        -------
        Optional[Dict]
            Registration data or None.
        """

        return JSONManager.find_by_field(
            config.REGISTRATIONS_FILE,
            "email",
            email
        )

    # ======================================================

    @staticmethod
    def is_email_registered(
        email: str
    ) -> bool:
        """
        Check whether an email is already used
        for an internship registration.

        Returns
        -------
        bool
            True if already registered,
            otherwise False.
        """

        registration = (
            JSONManager.find_registration_by_email(
                email
            )
        )

        return registration is not None

    # ======================================================

    @staticmethod
    def update_registration(
        registration_id: str,
        updated_data: Dict
    ) -> bool:
        """
        Update an existing registration.

        Parameters
        ----------
        registration_id : str
            Registration ID to update.

        updated_data : Dict
            Fields to update.

        Returns
        -------
        bool
            True if updated successfully,
            False if registration was not found.
        """

        return JSONManager.update_record(
            config.REGISTRATIONS_FILE,
            "registration_id",
            registration_id,
            updated_data
        )