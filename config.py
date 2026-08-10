"""
==============================================================================
                            SmartEnrollAI
                  AI Registration Assistant Configuration
------------------------------------------------------------------------------
Project     : SmartEnrollAI
Version     : 1.0.0
Developer   : Himanshu Chavda
Description : Central configuration file for the application.
==============================================================================
"""

from pathlib import Path

# ==============================================================================
# APPLICATION INFORMATION
# ==============================================================================

APP_NAME = "SmartEnrollAI"

VERSION_INFO = (1, 0, 0)

APP_VERSION = ".".join(map(str, VERSION_INFO))

APP_AUTHOR = "Himanshu Chavda"

APP_DESCRIPTION = (
    "AI-Powered Internship Registration & Student Support Assistant"
)

COMPANY_NAME = "Data Alcott Systems"

TASK_ID = "AI-SS-001"

PROJECT_AUTHOR = "Himanshu Chavda"

PROJECT_STATUS = "Development"

PROJECT_YEAR = "2026"

CREATED_DATE = "2026-08-04"

LICENSE = "MIT"

# ==============================================================================
# FLASK CONFIGURATION
# ==============================================================================

DEBUG = True

HOST = "127.0.0.1"

PORT = 5000

FLASK_ENV = "development"

SECRET_KEY = "SmartEnrollAI_Development_Secret_Key_2026"

# ==========================================
# User Status
# ==========================================

STATUS_ACTIVE = "Active"
STATUS_INACTIVE = "Inactive"
STATUS_BLOCKED = "Blocked"

SESSION_TIMEOUT_MINUTES = 30

# ==============================================================================
# PROJECT DIRECTORIES
# ==============================================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

STATIC_DIR = BASE_DIR / "static"

TEMPLATES_DIR = BASE_DIR / "templates"

LOGS_DIR = BASE_DIR / "logs"

REPORTS_DIR = BASE_DIR / "reports"

REQUIRED_DIRECTORIES = (
    DATA_DIR,
    STATIC_DIR,
    TEMPLATES_DIR,
    LOGS_DIR,
    REPORTS_DIR,
)

for directory in REQUIRED_DIRECTORIES:
    directory.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# JSON FILES
# ==============================================================================

USERS_FILE = DATA_DIR / "users.json"

REGISTRATIONS_FILE = DATA_DIR / "registrations.json"

INTENTS_FILE = DATA_DIR / "intents.json"

CHAT_HISTORY_FILE = DATA_DIR / "chat_history.json"

# ==============================================================================
# MACHINE LEARNING FILES
# ==============================================================================

MODEL_FILE = DATA_DIR / "model.pkl"

VECTORIZER_FILE = DATA_DIR / "vectorizer.pkl"

# ==============================================================================
# CHATBOT SETTINGS
# ==============================================================================

BOT_NAME = "SmartEnrollAI"

BOT_VERSION = "1.0"

WELCOME_MESSAGE = (
    "Hello! 👋 Welcome to SmartEnrollAI.\n\n"
    "I'm your AI Registration Assistant.\n"
    "I can help you register for internships, answer your questions, "
    "and guide you throughout the registration process.\n\n"
    "How may I assist you today?"
)

FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't understand your request.\n"
    "Could you please rephrase your question?"
)

GOODBYE_MESSAGE = (
    "Thank you for using SmartEnrollAI.\n"
    "Have a wonderful day! 👋"
)

INTENT_CONFIDENCE_THRESHOLD = 0.60

MAX_CHAT_HISTORY = 100

DEFAULT_THEME = "light"

APP_LOGO = "static/images/logo.png"

# ==============================================================================
# USER ROLES
# ==============================================================================

ADMIN_ROLE = "admin"

USER_ROLE = "user"

AVAILABLE_ROLES = (
    ADMIN_ROLE,
    USER_ROLE,
)

DEFAULT_ADMIN_USERNAME = "admin"

DEFAULT_ADMIN_EMAIL = "admin@smartenrollai.com"

# ==============================================================================
# REGISTRATION SETTINGS
# ==============================================================================

REGISTRATION_PREFIX = "SEA"

REGISTRATION_PADDING = 5

DEFAULT_REGISTRATION_STATUS = "Registered"

REGISTRATION_STATUS_PENDING = "Pending"

REGISTRATION_STATUS_COMPLETED = "Completed"

REGISTRATION_STATUS_CANCELLED = "Cancelled"


REQUIRED_REGISTRATION_FIELDS = (
    "full_name",
    "email",
    "phone",
    "college",
    "course",
    "program",
)

OPTIONAL_REGISTRATION_FIELDS = (
    "skills",
)

REGISTRATION_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==============================================================================
# DIALOG MANAGEMENT - REGISTRATION STATES
# ==============================================================================

REGISTRATION_STATE_IDLE = "idle"

REGISTRATION_STATE_NAME = "collect_name"

REGISTRATION_STATE_EMAIL = "collect_email"

REGISTRATION_STATE_PHONE = "collect_phone"

REGISTRATION_STATE_COLLEGE = "collect_college"

REGISTRATION_STATE_COURSE = "collect_course"

REGISTRATION_STATE_PROGRAM = "collect_program"

REGISTRATION_STATE_SKILLS = "collect_skills"

REGISTRATION_STATE_CONFIRM = "confirm_registration"

REGISTRATION_STATE_COMPLETED = "registration_completed"

REGISTRATION_STATE_CANCELLED = "registration_cancelled"


REGISTRATION_STATES = (
    REGISTRATION_STATE_IDLE,
    REGISTRATION_STATE_NAME,
    REGISTRATION_STATE_EMAIL,
    REGISTRATION_STATE_PHONE,
    REGISTRATION_STATE_COLLEGE,
    REGISTRATION_STATE_COURSE,
    REGISTRATION_STATE_PROGRAM,
    REGISTRATION_STATE_SKILLS,
    REGISTRATION_STATE_CONFIRM,
    REGISTRATION_STATE_COMPLETED,
    REGISTRATION_STATE_CANCELLED,
)

# ==============================================================================
# REGISTRATION CONFIRMATION
# ==============================================================================

CONFIRMATION_YES = (
    "yes",
    "y",
    "confirm",
    "confirmed",
    "continue",
)

CONFIRMATION_NO = (
    "no",
    "n",
    "cancel",
    "stop",
)

# ==============================================================================
# VALIDATION
# ==============================================================================

MIN_USERNAME_LENGTH = 3

MAX_USERNAME_LENGTH = 30

MIN_PASSWORD_LENGTH = 8

MIN_PHONE_LENGTH = 10

MAX_PHONE_LENGTH = 10

MAX_NAME_LENGTH = 60

FILE_ENCODING = "utf-8"

DATETIME_FORMAT = "%d-%m-%Y %I:%M:%S %p"

# ==============================================================================
# INTERNSHIP PROGRAMS
# ==============================================================================

AVAILABLE_PROGRAMS = (
    "Artificial Intelligence",
    "Machine Learning",
    "Data Science",
    "Python Development",
    "Data Analytics",
    "Web Development",
)

# ==============================================================================
# DASHBOARD
# ==============================================================================

DEFAULT_EXPORT_FORMAT = "json"

EXPORT_FORMATS = (
    "json",
    "csv",
)

CHART_COLORS = {
    "primary": "#2563EB",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "info": "#06B6D4",
}

ADMIN_DASHBOARD_PAGE_SIZE = 10

MAX_EXPORT_RECORDS = 10000

ENABLE_ADMIN_ANALYTICS = True

ENABLE_REGISTRATION_EXPORT = True

ENABLE_CHATBOT_ANALYTICS = True

# =============================================================================
# Gmail SMTP
# =============================================================================

EMAIL_ADDRESS = "yourgmail@gmail.com"

EMAIL_PASSWORD = "YOUR_16_CHARACTER_APP_PASSWORD"

