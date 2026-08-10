"""
===============================================================================
SmartEnrollAI
AI Registration Assistant
-------------------------------------------------------------------------------
File        : app.py
Module      : Application Bootstrap

Description :
    Main Flask application responsible for:

    • Creating the Flask application
    • Loading project configuration
    • Initializing required JSON files
    • Configuring sessions and application settings
    • Registering application blueprints
    • Providing application routes
    • Providing the main chatbot API endpoint
    • Handling HTTP errors
    • Starting the development server

Architecture
------------

    Frontend
        ↓
    Flask Application
        ↓
    Application Routes
        ↓
    Chatbot Blueprint
        ↓
    NLP Processing
        ↓
    Dialog Management
        ↓
    Registration Management
        ↓
    JSON Storage

Author      : Himanshu Chavda
===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

from datetime import timedelta

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import config

from auth import auth_bp
from chatbot import chatbot_bp
from admin import admin_bp
from json_manager import JSONManager


# =============================================================================
# APPLICATION INITIALIZATION
# =============================================================================

def initialize_application() -> None:
    """
    Initialize required SmartEnrollAI project resources.

    Creates required JSON files if they do not already exist.
    """

    required_files = [
        config.USERS_FILE,
        config.REGISTRATIONS_FILE,
    ]

    for file_path in required_files:

        JSONManager.ensure_file_exists(
            file_path
        )


# =============================================================================
# APPLICATION CONFIGURATION
# =============================================================================

def configure_application(app: Flask) -> None:
    """
    Configure Flask application settings.

    Parameters
    ----------
    app : Flask
        Flask application instance.
    """

    app.config.update(

        # ---------------------------------------------------------------------
        # Security
        # ---------------------------------------------------------------------

        SECRET_KEY=config.SECRET_KEY,

        # ---------------------------------------------------------------------
        # Session configuration
        # ---------------------------------------------------------------------

        PERMANENT_SESSION_LIFETIME=timedelta(
            days=30
        ),

        SESSION_COOKIE_HTTPONLY=True,

        SESSION_COOKIE_SAMESITE="Lax",

        # ---------------------------------------------------------------------
        # Development convenience
        # ---------------------------------------------------------------------

        TEMPLATES_AUTO_RELOAD=True,

        # ---------------------------------------------------------------------
        # JSON response configuration
        # ---------------------------------------------------------------------

        JSON_SORT_KEYS=False,
    )


# =============================================================================
# BLUEPRINT REGISTRATION
# =============================================================================

def register_blueprints(app: Flask) -> None:
    """
    Register all SmartEnrollAI application blueprints.

    Parameters
    ----------
    app : Flask
        Flask application instance.
    """

    # -------------------------------------------------------------------------
    # Authentication Blueprint
    # -------------------------------------------------------------------------

    app.register_blueprint(
        auth_bp
    )

    # -------------------------------------------------------------------------
    # Chatbot Blueprint
    # -------------------------------------------------------------------------

    app.register_blueprint(
        chatbot_bp
    )

    # -------------------------------------------------------------------------
    # Admin Blueprint
    # -------------------------------------------------------------------------

    app.register_blueprint(
        admin_bp
    )


# =============================================================================
# APPLICATION ROUTES
# =============================================================================

def register_routes(app: Flask) -> None:
    """
    Register application-level routes.
    """

    # =========================================================================
    # HOME
    # =========================================================================

    @app.route(
        "/",
        methods=["GET"]
    )
    def home():
        """
        Application entry point.

        Redirects the user to the authentication
        login page.
        """

        return redirect(
            url_for(
                "auth.login"
            )
        )

    # =========================================================================
    # CHAT API ALIAS
    # =========================================================================
    #
    # Purpose
    # -------
    #
    # Provides a clean application-level API endpoint:
    #
    #     POST /api/chat
    #
    # This endpoint forwards the request to the existing
    # chatbot blueprint route:
    #
    #     POST /chatbot/message
    #
    # Important
    # ---------
    #
    # The actual chatbot processing remains inside:
    #
    #     chatbot.py
    #
    # This avoids duplicating NLP, intent classification,
    # entity extraction, and dialog management logic.
    # =========================================================================

    @app.route(
        "/api/chat",
        methods=["POST"]
    )
    def api_chat():
        """
        Main SmartEnrollAI chatbot API.

        Expected JSON
        -------------

        {
            "message": "Hello"
        }

        Flow
        ----

        chat.js
            ↓
        POST /api/chat
            ↓
        Flask app.py
            ↓
        chatbot.py
            ↓
        DialogManager
            ↓
        JSON Response
        """

        # ---------------------------------------------------------------------
        # Validate request JSON
        # ---------------------------------------------------------------------

        if not request.is_json:

            return jsonify({

                "response":
                    "Invalid request. JSON data is required.",

                "error":
                    "Request must contain JSON."

            }), 400

        # ---------------------------------------------------------------------
        # Get request data
        # ---------------------------------------------------------------------

        data = request.get_json(
            silent=True
        )

        if not isinstance(
            data,
            dict
        ):

            return jsonify({

                "response":
                    "Invalid request data.",

                "error":
                    "JSON object expected."

            }), 400

        # ---------------------------------------------------------------------
        # Validate message
        # ---------------------------------------------------------------------

        message = data.get(
            "message",
            ""
        )

        if not isinstance(
            message,
            str
        ):

            return jsonify({

                "response":
                    "Message must be text.",

                "error":
                    "Invalid message type."

            }), 400

        message = message.strip()

        if not message:

            return jsonify({

                "response":
                    "Please enter your message.",

                "error":
                    "Empty message."

            }), 400

        # ---------------------------------------------------------------------
        # Optional user identification
        #
        # The current chatbot architecture does not yet require
        # user_id for processing, but the session value is prepared
        # here for future user-specific conversation management.
        # ---------------------------------------------------------------------

        user_id = session.get(
            "user_id"
        )

        # ---------------------------------------------------------------------
        # Forward request internally
        #
        # Instead of duplicating chatbot processing inside app.py,
        # send the validated request to the existing chatbot endpoint.
        # ---------------------------------------------------------------------

        with app.test_request_context(
            "/chatbot/message",
            method="POST",
            json={
                "message": message
            }
        ):

            from chatbot import chatbot_message

            response = chatbot_message()

        # ---------------------------------------------------------------------
        # Return chatbot response
        # ---------------------------------------------------------------------

        return response

    # =========================================================================
    # HEALTH CHECK
    # =========================================================================

    @app.route(
        "/health",
        methods=["GET"]
    )
    def health_check():
        """
        Return application health information.

        Useful for development, monitoring,
        and deployment checks.
        """

        return jsonify({

            "application":
                config.APP_NAME,

            "version":
                config.APP_VERSION,

            "status":
                "Running",

        }), 200


# =============================================================================
# ERROR HANDLERS
# =============================================================================

def register_error_handlers(app: Flask) -> None:
    """
    Register application-wide HTTP error handlers.
    """

    # =========================================================================
    # 400 - BAD REQUEST
    # =========================================================================

    @app.errorhandler(400)
    def bad_request(error):
        """
        Handle HTTP 400 Bad Request errors.
        """

        return (

            render_template(

                "errors/400.html",

                title="Bad Request",

            ),

            400,

        )

    # =========================================================================
    # 403 - FORBIDDEN
    # =========================================================================

    @app.errorhandler(403)
    def forbidden(error):
        """
        Handle HTTP 403 Forbidden errors.
        """

        return (

            render_template(

                "errors/403.html",

                title="Access Denied",

            ),

            403,

        )

    # =========================================================================
    # 404 - NOT FOUND
    # =========================================================================

    @app.errorhandler(404)
    def page_not_found(error):
        """
        Handle HTTP 404 Page Not Found errors.
        """

        return (

            render_template(

                "errors/404.html",

                title="Page Not Found",

            ),

            404,

        )

    # =========================================================================
    # 500 - INTERNAL SERVER ERROR
    # =========================================================================

    @app.errorhandler(500)
    def internal_server_error(error):
        """
        Handle HTTP 500 Internal Server errors.
        """

        return (

            render_template(

                "errors/500.html",

                title="Server Error",

            ),

            500,

        )


# =============================================================================
# APPLICATION FACTORY
# =============================================================================

def create_app() -> Flask:
    """
    Create and configure the SmartEnrollAI
    Flask application.

    Returns
    -------
    Flask
        Fully configured Flask application.
    """

    # -------------------------------------------------------------------------
    # Create Flask application
    # -------------------------------------------------------------------------

    app = Flask(

        __name__,

        template_folder="templates",

        static_folder="static",

    )

    # -------------------------------------------------------------------------
    # Configure application
    # -------------------------------------------------------------------------

    configure_application(
        app
    )

    # -------------------------------------------------------------------------
    # Initialize project resources
    # -------------------------------------------------------------------------

    initialize_application()

    # -------------------------------------------------------------------------
    # Register blueprints
    # -------------------------------------------------------------------------

    register_blueprints(
        app
    )

    # -------------------------------------------------------------------------
    # Register application routes
    # -------------------------------------------------------------------------

    register_routes(
        app
    )

    # -------------------------------------------------------------------------
    # Register error handlers
    # -------------------------------------------------------------------------

    register_error_handlers(
        app
    )

    return app


# =============================================================================
# APPLICATION INSTANCE
# =============================================================================

app = create_app()


# =============================================================================
# ROUTE INFORMATION
# =============================================================================

def print_registered_routes(
    app: Flask
) -> None:
    """
    Print all registered Flask routes.

    Useful during development for quickly
    verifying blueprint and application
    registration.
    """

    print(
        "\n" + "=" * 78
    )

    print(
        " Registered SmartEnrollAI Routes"
    )

    print(
        "=" * 78
    )

    for rule in sorted(

        app.url_map.iter_rules(),

        key=lambda item: str(
            item
        )

    ):

        methods = ", ".join(

            sorted(

                method

                for method in rule.methods

                if method not in {

                    "HEAD",

                    "OPTIONS",

                }

            )

        )

        print(

            f"{rule.endpoint:35} "

            f"{methods:15} "

            f"{rule}"

        )

    print(
        "=" * 78 + "\n"
    )


# =============================================================================
# APPLICATION STARTUP
# =============================================================================

def print_startup_information() -> None:
    """
    Display SmartEnrollAI startup information.
    """

    print(
        "\n" + "=" * 78
    )

    print(
        " SmartEnrollAI - AI Registration Assistant"
    )

    print(
        "=" * 78
    )

    print(

        f" Application    : "

        f"{config.APP_NAME}"

    )

    print(

        f" Version        : "

        f"{config.APP_VERSION}"

    )

    print(

        f" Environment    : "

        f"{config.FLASK_ENV}"

    )

    print(

        f" Debug Mode     : "

        f"{config.DEBUG}"

    )

    print(

        f" Host           : "

        f"{config.HOST}"

    )

    print(

        f" Port           : "

        f"{config.PORT}"

    )

    print(

        f" Author         : "

        f"{config.APP_AUTHOR}"

    )

    print(
        "-" * 78
    )

    print(
        " Application Status : Running"
    )

    print(

        " Web URL            : "

        f"http://{config.HOST}:{config.PORT}"

    )

    print(
        "=" * 78
    )

    print(
        " SmartEnrollAI is ready."
    )

    print(
        "=" * 78 + "\n"
    )


# =============================================================================
# APPLICATION ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    print_startup_information()

    print_registered_routes(
        app
    )

    app.run(

        host=config.HOST,

        port=config.PORT,

        debug=config.DEBUG,

    )