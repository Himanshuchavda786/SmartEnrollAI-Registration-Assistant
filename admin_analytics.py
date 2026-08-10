"""
===============================================================================
SmartEnrollAI
Admin Analytics Module
===============================================================================

Purpose
-------
Provides analytics and dashboard data based on student registrations.

Responsibilities
----------------
1. Read registration data
2. Calculate dashboard KPI cards
3. Calculate registrations by program
4. Calculate registrations over time
5. Calculate top colleges
6. Provide clean Python dictionaries and lists
7. Handle missing or invalid registration data safely

Architecture
------------

registrations.json
        ↓
Registration Data
        ↓
AdminAnalytics
        ↓
KPI Calculations
        ↓
Chart Calculations
        ↓
Python Dictionary / List
        ↓
admin.py
        ↓
Admin Dashboard

Author
------
Himanshu Chavda
===============================================================================
"""

from collections import Counter
from datetime import datetime, date

import config
from json_manager import JSONManager
from logger import logger


# =============================================================================
# ADMIN ANALYTICS CLASS
# =============================================================================

class AdminAnalytics:
    """
    SmartEnrollAI analytics engine.

    Reads registration data and provides meaningful statistics
    for the admin dashboard.
    """

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(self):
        """
        Initialize analytics engine.
        """

        self.registrations_file = config.REGISTRATIONS_FILE

        logger.info(
            "AdminAnalytics initialized successfully."
        )

    # =========================================================================
    # GET REGISTRATIONS
    # =========================================================================

    def get_registrations(self):
        """
        Load all registrations safely.

        Returns
        -------
        list
            List of registration dictionaries.
        """

        try:

            registrations = JSONManager.read_json(
                self.registrations_file
            )

            # -----------------------------------------------------------------
            # Safety validation
            # -----------------------------------------------------------------

            if not isinstance(
                registrations,
                list
            ):

                logger.warning(
                    "Registration data is not a list. "
                    "Using an empty list."
                )

                return []

            # -----------------------------------------------------------------
            # Keep only valid dictionaries
            # -----------------------------------------------------------------

            valid_registrations = []

            for registration in registrations:

                if isinstance(
                    registration,
                    dict
                ):

                    valid_registrations.append(
                        registration
                    )

            return valid_registrations

        except Exception as error:

            logger.exception(
                f"Unable to load registrations for analytics: "
                f"{error}"
            )

            return []

    # =========================================================================
    # GET REGISTRATION DATE
    # =========================================================================

    def get_registration_date(
        self,
        registration
    ):
        """
        Extract and convert registration date safely.

        Supports common date fields:

        - created_at
        - registration_date
        - registered_at
        - timestamp
        - date

        Returns
        -------
        date or None
        """

        if not isinstance(
            registration,
            dict
        ):

            return None

        possible_date_fields = [

            "created_at",
            "registration_date",
            "registered_at",
            "timestamp",
            "date"

        ]

        for field in possible_date_fields:

            value = registration.get(
                field
            )

            if not value:
                continue

            # -------------------------------------------------------------
            # Already a datetime
            # -------------------------------------------------------------

            if isinstance(
                value,
                datetime
            ):

                return value.date()

            # -------------------------------------------------------------
            # Already a date
            # -------------------------------------------------------------

            if isinstance(
                value,
                date
            ):

                return value

            # -------------------------------------------------------------
            # String conversion
            # -------------------------------------------------------------

            if isinstance(
                value,
                str
            ):

                value = value.strip()

                if not value:
                    continue

                possible_formats = [

                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d",
                    "%d-%m-%Y",
                    "%d/%m/%Y",
                    "%Y/%m/%d"

                ]

                for date_format in possible_formats:

                    try:

                        return datetime.strptime(
                            value,
                            date_format
                        ).date()

                    except ValueError:

                        continue

                # ---------------------------------------------------------
                # ISO format fallback
                # ---------------------------------------------------------

                try:

                    return datetime.fromisoformat(
                        value.replace(
                            "Z",
                            "+00:00"
                        )
                    ).date()

                except (
                    ValueError,
                    TypeError
                ):

                    continue

        return None

    # =========================================================================
    # GET STATUS
    # =========================================================================

    def get_status(
        self,
        registration
    ):
        """
        Return normalized registration status.
        """

        if not isinstance(
            registration,
            dict
        ):

            return ""

        status = registration.get(
            "status",
            ""
        )

        if status is None:

            return ""

        return str(
            status
        ).strip().lower()

    # =========================================================================
    # DASHBOARD KPIs
    # =========================================================================

    def get_dashboard_kpis(self):
        """
        Calculate meaningful dashboard KPI cards.

        Returns
        -------
        dict

        Example
        -------

        {
            "total_registrations": 120,
            "today_registrations": 8,
            "completed_registrations": 115,
            "unique_colleges": 34
        }
        """

        registrations = self.get_registrations()

        total_registrations = len(
            registrations
        )

        today = date.today()

        today_registrations = 0

        completed_registrations = 0

        colleges = set()

        for registration in registrations:

            # -------------------------------------------------------------
            # Today's registrations
            # -------------------------------------------------------------

            registration_date = (
                self.get_registration_date(
                    registration
                )
            )

            if registration_date == today:

                today_registrations += 1

            # -------------------------------------------------------------
            # Completed registrations
            # -------------------------------------------------------------

            status = self.get_status(
                registration
            )

            if status in [

                "completed",
                "complete",
                "success",
                "successful"

            ]:

                completed_registrations += 1

            # -------------------------------------------------------------
            # Unique colleges
            # -------------------------------------------------------------

            college = registration.get(
                "college"
            )

            if college:

                college = str(
                    college
                ).strip()

                if college:

                    colleges.add(
                        college.lower()
                    )

        return {

            "total_registrations":
                total_registrations,

            "today_registrations":
                today_registrations,

            "completed_registrations":
                completed_registrations,

            "unique_colleges":
                len(colleges)

        }

    # =========================================================================
    # REGISTRATIONS BY PROGRAM
    # =========================================================================

    def get_program_statistics(self):
        """
        Calculate registrations grouped by internship program.

        Returns
        -------
        list

        Example
        -------

        [
            {
                "program": "Artificial Intelligence",
                "count": 45
            },
            {
                "program": "Machine Learning",
                "count": 28
            }
        ]
        """

        registrations = self.get_registrations()

        program_counter = Counter()

        for registration in registrations:

            program = registration.get(
                "program"
            )

            if not program:
                continue

            program = str(
                program
            ).strip()

            if not program:
                continue

            program_counter[
                program
            ] += 1

        program_data = []

        for program, count in (
            program_counter.most_common()
        ):

            program_data.append({

                "program":
                    program,

                "count":
                    count

            })

        return program_data

    # =========================================================================
    # REGISTRATIONS OVER TIME
    # =========================================================================

    def get_registrations_over_time(
        self
    ):
        """
        Calculate number of registrations by date.

        Returns
        -------
        list

        Example
        -------

        [
            {
                "date": "2026-08-01",
                "count": 5
            },
            {
                "date": "2026-08-02",
                "count": 8
            }
        ]
        """

        registrations = self.get_registrations()

        date_counter = Counter()

        for registration in registrations:

            registration_date = (
                self.get_registration_date(
                    registration
                )
            )

            if registration_date is None:
                continue

            date_counter[
                registration_date
            ] += 1

        timeline_data = []

        for registration_date in sorted(
            date_counter.keys()
        ):

            timeline_data.append({

                "date":
                    registration_date.isoformat(),

                "count":
                    date_counter[
                        registration_date
                    ]

            })

        return timeline_data

    # =========================================================================
    # TOP COLLEGES
    # =========================================================================

    def get_top_colleges(
        self,
        limit=10
    ):
        """
        Calculate colleges with the highest number of registrations.

        Parameters
        ----------
        limit : int
            Maximum number of colleges to return.

        Returns
        -------
        list

        Example
        -------

        [
            {
                "college": "ABC Engineering College",
                "count": 25
            },
            {
                "college": "XYZ University",
                "count": 18
            }
        ]
        """

        registrations = self.get_registrations()

        college_counter = Counter()

        college_names = {}

        for registration in registrations:

            college = registration.get(
                "college"
            )

            if not college:
                continue

            college = str(
                college
            ).strip()

            if not college:
                continue

            normalized_college = college.lower()

            college_counter[
                normalized_college
            ] += 1

            # Keep original formatted college name
            if normalized_college not in college_names:

                college_names[
                    normalized_college
                ] = college

        top_colleges = []

        try:

            limit = int(
                limit
            )

        except (
            TypeError,
            ValueError
        ):

            limit = 10

        if limit < 1:

            limit = 10

        for normalized_college, count in (
            college_counter.most_common(
                limit
            )
        ):

            top_colleges.append({

                "college":
                    college_names.get(
                        normalized_college,
                        normalized_college
                    ),

                "count":
                    count

            })

        return top_colleges

    # =========================================================================
    # STATUS STATISTICS
    # =========================================================================

    def get_status_statistics(self):
        """
        Calculate registration counts grouped by status.

        Useful for future dashboard expansion.

        Returns
        -------
        list
        """

        registrations = self.get_registrations()

        status_counter = Counter()

        for registration in registrations:

            status = registration.get(
                "status",
                "Unknown"
            )

            if not status:

                status = "Unknown"

            status = str(
                status
            ).strip()

            if not status:

                status = "Unknown"

            status_counter[
                status
            ] += 1

        status_data = []

        for status, count in (
            status_counter.most_common()
        ):

            status_data.append({

                "status":
                    status,

                "count":
                    count

            })

        return status_data

    # =========================================================================
    # COMPLETE DASHBOARD DATA
    # =========================================================================

    def get_dashboard_data(self):
        """
        Return all information required for the main admin dashboard.

        Returns
        -------
        dict
        """

        return {

            "kpis":
                self.get_dashboard_kpis(),

            "program_statistics":
                self.get_program_statistics(),

            "registrations_over_time":
                self.get_registrations_over_time(),

            "top_colleges":
                self.get_top_colleges(
                    limit=10
                )

        }

    # =========================================================================
    # COMPLETE ANALYTICS DATA
    # =========================================================================

    def get_analytics_data(self):
        """
        Return complete analytics information.

        This can be used by the analytics page
        and future API endpoints.
        """

        registrations = self.get_registrations()

        return {

            "kpis":
                self.get_dashboard_kpis(),

            "program_statistics":
                self.get_program_statistics(),

            "registrations_over_time":
                self.get_registrations_over_time(),

            "top_colleges":
                self.get_top_colleges(
                    limit=10
                ),

            "status_statistics":
                self.get_status_statistics(),

            "total_records":
                len(
                    registrations
                )

        }


# =============================================================================
# DEVELOPMENT TEST
# =============================================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("              SmartEnrollAI")
    print("           ADMIN ANALYTICS TEST")
    print("=" * 70)

    analytics = AdminAnalytics()

    # =========================================================================
    # KPI TEST
    # =========================================================================

    print()
    print("DASHBOARD KPIs")
    print("-" * 70)

    kpis = analytics.get_dashboard_kpis()

    for key, value in kpis.items():

        print(
            f"{key:30}: {value}"
        )

    # =========================================================================
    # PROGRAM STATISTICS
    # =========================================================================

    print()
    print("REGISTRATIONS BY PROGRAM")
    print("-" * 70)

    programs = (
        analytics.get_program_statistics()
    )

    if programs:

        for item in programs:

            print(
                f"{item['program']:30}: "
                f"{item['count']}"
            )

    else:

        print(
            "No program data available."
        )

    # =========================================================================
    # REGISTRATIONS OVER TIME
    # =========================================================================

    print()
    print("REGISTRATIONS OVER TIME")
    print("-" * 70)

    timeline = (
        analytics.get_registrations_over_time()
    )

    if timeline:

        for item in timeline:

            print(
                f"{item['date']:30}: "
                f"{item['count']}"
            )

    else:

        print(
            "No date data available."
        )

    # =========================================================================
    # TOP COLLEGES
    # =========================================================================

    print()
    print("TOP COLLEGES")
    print("-" * 70)

    colleges = (
        analytics.get_top_colleges()
    )

    if colleges:

        for item in colleges:

            print(
                f"{item['college']:30}: "
                f"{item['count']}"
            )

    else:

        print(
            "No college data available."
        )

    # =========================================================================
    # COMPLETE DASHBOARD DATA
    # =========================================================================

    print()
    print("COMPLETE DASHBOARD DATA")
    print("-" * 70)

    dashboard_data = (
        analytics.get_dashboard_data()
    )

    print(
        dashboard_data
    )

    print()
    print("=" * 70)
    print("          ADMIN ANALYTICS TEST COMPLETED")
    print("=" * 70)