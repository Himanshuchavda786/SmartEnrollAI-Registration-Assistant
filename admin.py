"""
===============================================================================
SmartEnrollAI
Admin Module
===============================================================================

Purpose
-------
Provides the admin panel routes and API endpoints.

Responsibilities
----------------
1. Create the admin Blueprint
2. Render the admin dashboard
3. Render the registrations page
4. Render the analytics page
5. Provide dashboard API data
6. Provide registration API data
7. Provide analytics API data
8. Connect AdminAnalytics with the frontend
9. Handle invalid data safely
10. Keep admin backend logic modular and clean

Architecture
------------

registrations.json
        ↓
JSONManager
        ↓
AdminAnalytics
        ↓
admin.py
        ↓
Admin Blueprint
        ↓
HTML Pages / JSON APIs

Routes
------

Pages
-----
GET /admin/
GET /admin/dashboard
GET /admin/registrations
GET /admin/analytics

APIs
----
GET /admin/api/dashboard
GET /admin/api/registrations
GET /admin/api/analytics

Author
------
Himanshu Chavda
===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================
from datetime import datetime
from io import BytesIO

import pandas as pd
import json

from flask import (
    Blueprint,
    jsonify,
    render_template,
    send_file
)

from admin_analytics import AdminAnalytics
from logger import logger


# =============================================================================
# CREATE ADMIN BLUEPRINT
# =============================================================================

admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# =============================================================================
# INITIALIZE ADMIN ANALYTICS
# =============================================================================

admin_analytics = AdminAnalytics()


logger.info(
    "SmartEnrollAI admin module initialized successfully."
)


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_safe_registrations():
    """
    Safely return registration data.

    Returns
    -------
    list
        List of valid registration dictionaries.
    """

    try:

        registrations = (
            admin_analytics.get_registrations()
        )

        if not isinstance(
            registrations,
            list
        ):

            logger.warning(
                "Invalid registration data received. "
                "Using empty registration list."
            )

            return []

        return registrations

    except Exception as error:

        logger.exception(
            f"Unable to load registrations: {error}"
        )

        return []

# =============================================================================
# EXPORT HELPER FUNCTIONS
# =============================================================================

def create_export_filename(
    extension
):
    """
    Create a professional timestamped filename
    for registration exports.

    Parameters
    ----------
    extension : str
        File extension without the dot.

    Returns
    -------
    str
        Generated export filename.
    """

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    return (
        "smartenrollai_registrations_"
        f"{timestamp}.{extension}"
    )

# =============================================================================
# ADMIN HOME
# =============================================================================

@admin_bp.route(
    "/",
    methods=["GET"]
)
def admin_home():
    """
    Admin panel entry point.

    Redirect-style dashboard rendering without
    creating unnecessary additional logic.
    """

    try:

        dashboard_data = (
            admin_analytics.get_dashboard_data()
        )

        return render_template(
            "admin/dashboard.html",
            dashboard_data=dashboard_data,
            active_page="dashboard"
        )

    except Exception as error:

        logger.exception(
            f"Admin dashboard error: {error}"
        )

        return render_template(
            "admin/dashboard.html",
            dashboard_data={
                "kpis": {},
                "program_statistics": [],
                "registrations_over_time": [],
                "top_colleges": []
            },
            active_page="dashboard"
        )


# =============================================================================
# ADMIN DASHBOARD
# =============================================================================

@admin_bp.route(
    "/dashboard",
    methods=["GET"]
)
def dashboard():
    """
    Render the SmartEnrollAI admin dashboard.

    Displays:

    - Total registrations
    - Today's registrations
    - Completed registrations
    - Unique colleges
    - Registrations by program
    - Registrations over time
    - Top colleges
    """

    try:

        dashboard_data = (
            admin_analytics.get_dashboard_data()
        )

        logger.info(
            "Admin dashboard data loaded successfully."
        )

        return render_template(
            "admin/dashboard.html",
            dashboard_data=dashboard_data,
            active_page="dashboard"
        )

    except Exception as error:

        logger.exception(
            f"Unable to render admin dashboard: {error}"
        )

        return render_template(
            "admin/dashboard.html",
            dashboard_data={
                "kpis": {},
                "program_statistics": [],
                "registrations_over_time": [],
                "top_colleges": []
            },
            active_page="dashboard"
        )


# =============================================================================
# REGISTRATIONS PAGE
# =============================================================================

@admin_bp.route(
    "/registrations",
    methods=["GET"]
)
def registrations():
    """
    Render the registration management page.

    Displays all student internship registrations.
    """

    try:

        registration_data = (
            get_safe_registrations()
        )

        logger.info(
            f"Admin registrations page loaded. "
            f"Total records: {len(registration_data)}"
        )

        return render_template(
            "admin/registrations.html",
            registrations=registration_data,
            total_registrations=len(
                registration_data
            ),
            active_page="registrations"
        )

    except Exception as error:

        logger.exception(
            f"Unable to render registrations page: {error}"
        )

        return render_template(
            "admin/registrations.html",
            registrations=[],
            total_registrations=0,
            active_page="registrations"
        )


# =============================================================================
# ANALYTICS PAGE
# =============================================================================

@admin_bp.route(
    "/analytics",
    methods=["GET"]
)
def analytics():
    """
    Render the detailed analytics page.

    Displays:

    - Dashboard KPIs
    - Program statistics
    - Registration timeline
    - Top colleges
    - Status statistics
    """

    try:

        analytics_data = (
            admin_analytics.get_analytics_data()
        )

        logger.info(
            "Admin analytics data loaded successfully."
        )

        return render_template(
            "admin/analytics.html",
            analytics_data=analytics_data,
            active_page="analytics"
        )

    except Exception as error:

        logger.exception(
            f"Unable to render analytics page: {error}"
        )

        return render_template(
            "admin/analytics.html",
            analytics_data={
                "kpis": {},
                "program_statistics": [],
                "registrations_over_time": [],
                "top_colleges": [],
                "status_statistics": [],
                "total_records": 0
            },
            active_page="analytics"
        )


# =============================================================================
# API - DASHBOARD DATA
# =============================================================================

@admin_bp.route(
    "/api/dashboard",
    methods=["GET"]
)
def dashboard_api():
    """
    Return complete dashboard data as JSON.

    Example Response
    ----------------

    {
        "success": true,
        "data": {
            "kpis": {},
            "program_statistics": [],
            "registrations_over_time": [],
            "top_colleges": []
        }
    }
    """

    try:

        dashboard_data = (
            admin_analytics.get_dashboard_data()
        )

        return jsonify({

            "success":
                True,

            "data":
                dashboard_data

        }), 200

    except Exception as error:

        logger.exception(
            f"Dashboard API error: {error}"
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to load dashboard data.",

            "data": {
                "kpis": {},
                "program_statistics": [],
                "registrations_over_time": [],
                "top_colleges": []
            }

        }), 500


# =============================================================================
# API - REGISTRATIONS
# =============================================================================

@admin_bp.route(
    "/api/registrations",
    methods=["GET"]
)
def registrations_api():
    """
    Return all registrations as JSON.

    Example Response
    ----------------

    {
        "success": true,
        "total": 120,
        "data": []
    }
    """

    try:

        registration_data = (
            get_safe_registrations()
        )

        return jsonify({

            "success":
                True,

            "total":
                len(
                    registration_data
                ),

            "data":
                registration_data

        }), 200

    except Exception as error:

        logger.exception(
            f"Registrations API error: {error}"
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to load registrations.",

            "total":
                0,

            "data":
                []

        }), 500

# =============================================================================
# EXPORT - JSON
# =============================================================================

@admin_bp.route(
    "/export/json",
    methods=["GET"]
)
def export_registrations_json():
    """
    Export all student registration records
    as a downloadable JSON file.

    Route
    -----
    GET /admin/export/json
    """

    try:

        # ---------------------------------------------------------------------
        # Load registration data safely
        # ---------------------------------------------------------------------

        registration_data = (
            get_safe_registrations()
        )

        # ---------------------------------------------------------------------
        # Convert Python data into formatted JSON
        # ---------------------------------------------------------------------

        json_data = json.dumps(

            registration_data,

            indent=4,

            ensure_ascii=False,

            default=str

        )

        # ---------------------------------------------------------------------
        # Create in-memory file
        # ---------------------------------------------------------------------

        json_buffer = BytesIO()

        json_buffer.write(

            json_data.encode(
                "utf-8"
            )

        )

        json_buffer.seek(
            0
        )

        # ---------------------------------------------------------------------
        # Create filename
        # ---------------------------------------------------------------------

        filename = (
            create_export_filename(
                "json"
            )
        )

        # ---------------------------------------------------------------------
        # Log export
        # ---------------------------------------------------------------------

        logger.info(

            "Registration JSON export completed. "

            f"Records exported: "

            f"{len(registration_data)}"

        )

        # ---------------------------------------------------------------------
        # Send downloadable file
        # ---------------------------------------------------------------------

        return send_file(

            json_buffer,

            mimetype="application/json",

            as_attachment=True,

            download_name=filename

        )

    except Exception as error:

        logger.exception(

            "Unable to export registrations as JSON: "

            f"{error}"

        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to export registrations as JSON."

        }), 500

# =============================================================================
# EXPORT - CSV
# =============================================================================

@admin_bp.route(
    "/export/csv",
    methods=["GET"]
)
def export_registrations_csv():
    """
    Export all student registration records
    as a downloadable CSV file.

    Route
    -----
    GET /admin/export/csv
    """

    try:

        # ---------------------------------------------------------------------
        # Load registration data safely
        # ---------------------------------------------------------------------

        registration_data = (
            get_safe_registrations()
        )

        # ---------------------------------------------------------------------
        # Convert registration data into DataFrame
        # ---------------------------------------------------------------------

        dataframe = pd.DataFrame(
            registration_data
        )

        # ---------------------------------------------------------------------
        # Create in-memory CSV text buffer
        # ---------------------------------------------------------------------

        csv_buffer = StringIO()

        dataframe.to_csv(

            csv_buffer,

            index=False

        )

        # ---------------------------------------------------------------------
        # Convert text CSV into binary buffer for Flask
        # ---------------------------------------------------------------------

        csv_bytes = BytesIO(

            csv_buffer.getvalue().encode(
                "utf-8-sig"
            )

        )

        csv_bytes.seek(
            0
        )

        # ---------------------------------------------------------------------
        # Create filename
        # ---------------------------------------------------------------------

        filename = (
            create_export_filename(
                "csv"
            )
        )

        # ---------------------------------------------------------------------
        # Log export
        # ---------------------------------------------------------------------

        logger.info(

            "Registration CSV export completed. "

            f"Records exported: "

            f"{len(registration_data)}"

        )

        # ---------------------------------------------------------------------
        # Send downloadable file
        # ---------------------------------------------------------------------

        return send_file(

            csv_bytes,

            mimetype=(
                "text/csv; "
                "charset=utf-8"
            ),

            as_attachment=True,

            download_name=filename

        )

    except Exception as error:

        logger.exception(

            "Unable to export registrations as CSV: "

            f"{error}"

        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to export registrations as CSV."

        }), 500

# =============================================================================
# API - ANALYTICS
# =============================================================================

@admin_bp.route(
    "/api/analytics",
    methods=["GET"]
)
def analytics_api():
    """
    Return complete analytics data as JSON.

    Example Response
    ----------------

    {
        "success": true,
        "data": {
            "kpis": {},
            "program_statistics": [],
            "registrations_over_time": [],
            "top_colleges": [],
            "status_statistics": [],
            "total_records": 0
        }
    }
    """

    try:

        analytics_data = (
            admin_analytics.get_analytics_data()
        )

        return jsonify({

            "success":
                True,

            "data":
                analytics_data

        }), 200

    except Exception as error:

        logger.exception(
            f"Analytics API error: {error}"
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to load analytics data.",

            "data": {
                "kpis": {},
                "program_statistics": [],
                "registrations_over_time": [],
                "top_colleges": [],
                "status_statistics": [],
                "total_records": 0
            }

        }), 500


# =============================================================================
# DEVELOPMENT TEST
# =============================================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("                    SmartEnrollAI")
    print("                  ADMIN MODULE TEST")
    print("=" * 70)

    # =========================================================================
    # REGISTRATIONS
    # =========================================================================

    registrations_data = (
        get_safe_registrations()
    )

    print()
    print(
        f"TOTAL REGISTRATIONS: "
        f"{len(registrations_data)}"
    )

    # =========================================================================
    # DASHBOARD
    # =========================================================================

    print()
    print("DASHBOARD DATA")
    print("-" * 70)

    dashboard_data = (
        admin_analytics.get_dashboard_data()
    )

    print(
        dashboard_data
    )

    # =========================================================================
    # ANALYTICS
    # =========================================================================

    print()
    print("ANALYTICS DATA")
    print("-" * 70)

    analytics_data = (
        admin_analytics.get_analytics_data()
    )

    print(
        analytics_data
    )

    print()
    print("=" * 70)
    print("              ADMIN MODULE TEST COMPLETED")
    print("=" * 70)