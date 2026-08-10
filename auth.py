"""
===============================================================================
 SmartEnrollAI
 AI Registration Assistant
-------------------------------------------------------------------------------
 File        : auth.py
 Description : Authentication Module
               - Flask Blueprint
               - Password Hashing
               - Session Management
               - Authentication Decorators
               - Helper Functions

 Author      : Himanshu Chavda
===============================================================================
"""

# =============================================================================
# Imports
# =============================================================================

from datetime import datetime, timedelta
import uuid
import config
from functools import wraps
import random
import smtplib
from email.mime.text import MIMEText

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from json_manager import JSONManager
from validator import Validator

# =============================================================================
# Authentication Blueprint
# =============================================================================

auth_bp = Blueprint(
    name="auth",
    import_name=__name__
)


# =============================================================================
# Password Utilities (Helper Functions)
# =============================================================================

def hash_password(password: str) -> str:
    """
    Convert a plain text password into a secure hash.

    Parameters
    ----------
    password : str

    Returns
    -------
    str
        Secure hashed password.
    """

    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a user password.

    Parameters
    ----------
    password : str
    password_hash : str

    Returns
    -------
    bool
    """

    return check_password_hash(password_hash, password)


# =============================================================================
# Session Helper Functions
# =============================================================================

def login_user(user: dict) -> None:
    """
    Store authenticated user information in Flask session.

    Parameters
    ----------
    user : dict
    """

    session["logged_in"] = True
    session["user_id"] = user["user_id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    session["full_name"] = user["full_name"]

# =============================================================================
# Send OTP Email
# =============================================================================

def send_otp_email(receiver_email: str, otp: str) -> bool:
    """
    Send OTP email using Gmail SMTP.
    """

    sender_email = config.EMAIL_ADDRESS
    sender_password = config.EMAIL_PASSWORD

    subject = "SmartEnrollAI - Password Reset OTP"

    body = f"""
Hello,

Your SmartEnrollAI password reset OTP is:

{otp}

This OTP is valid for 5 minutes.

If you did not request this password reset, please ignore this email.

Regards,
SmartEnrollAI Team
"""

    message = MIMEText(body)

    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = receiver_email

    try:

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(
                sender_email,
                sender_password
            )

            server.send_message(message)

        return True

    except Exception as e:

        print("Email Error:", e)

        return False

def logout_user() -> None:
    """
    Clear current user session.
    """

    session.clear()


def current_user() -> dict | None:
    """
    Return current logged in user.

    Returns
    -------
    dict | None
    """

    if not session.get("logged_in"):
        return None

    return {
        "id": session.get("user_id"),
        "username": session.get("username"),
        "role": session.get("role"),
        "full_name": session.get("full_name")
    }

def is_admin() -> bool:
    """
    Returns True if current user is administrator.
    """

    return session.get("role") == "admin"

# =============================================================================
# User Lookup Helpers
# =============================================================================

def get_all_users() -> list:
    """
    Read all users from users.json.

    Returns
    -------
    list
    """

    return JSONManager.read_json(config.USERS_FILE)


def get_user_by_username(username: str) -> dict | None:
    """
    Find a user by username.

    Parameters
    ----------
    username : str

    Returns
    -------
    dict | None
    """

    users = get_all_users()

    for user in users:

        if user["username"].lower() == username.lower():
            return user

    return None


def username_exists(username: str) -> bool:
    """
    Check whether a username already exists.

    Parameters
    ----------
    username : str

    Returns
    -------
    bool
    """

    return get_user_by_username(username) is not None

def email_exists(email: str) -> bool:
    """
    Check whether an email already exists.

    Parameters
    ----------
    email : str

    Returns
    -------
    bool
    """

    users = get_all_users()

    for user in users:

        if user["email"].lower() == email.lower():
            return True

    return False

def phone_exists(phone: str) -> bool:
    """
    Check whether a phone number already exists.

    Parameters
    ----------
    phone : str

    Returns
    -------
    bool
    """

    users = get_all_users()

    for user in users:

        if user["phone"] == phone:
            return True

    return False

# =============================================================================
# Authentication Decorators (Login Required Decorator)
# =============================================================================

def login_required(view_function):
    """
    Allow access only to authenticated users.
    """

    @wraps(view_function)
    def wrapper(*args, **kwargs):

        if not session.get("logged_in"):

            flash(
                "Please login to continue.",
                "warning"
            )

            return redirect(
                url_for("auth.login")
            )

        return view_function(*args, **kwargs)

    return wrapper

# ----------------------------------------------------
# Admin Required Decorator
# ----------------------------------------------------

def admin_required(view_function):
    """
    Allow access only to administrators.
    """

    @wraps(view_function)
    def wrapper(*args, **kwargs):

        if not session.get("logged_in"):

            flash(
                "Please login first.",
                "warning"
            )

            return redirect(
                url_for("auth.login")
            )

        if session.get("role") != "admin":

            flash(
                "Administrator access required.",
                "danger"
            )

            return redirect(
                url_for("home")
            )

        return view_function(*args, **kwargs)

    return wrapper

# ----------------------------------------------------
# Signup Route
# ----------------------------------------------------

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """
    User Registration
    """

    if session.get("logged_in"):

        if session.get("role") == "admin":
            return redirect(url_for("admin.dashboard"))

        return redirect(url_for("chatbot.chat"))

    if request.method == "GET":
        return render_template("signup.html")

    # --------------------------------------------------
    # Read Form Data
    # --------------------------------------------------

    full_name = request.form.get("full_name", "").strip()
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    # --------------------------------------------------
    # Validate Inputs
    # --------------------------------------------------

    valid, message = Validator.validate_name(full_name)
    if not valid:
        flash(message, "danger")
        return render_template("signup.html")

    valid, message = Validator.validate_username(username)
    if not valid:
        flash(message, "danger")
        return render_template("signup.html")

    valid, message = Validator.validate_email(email)
    if not valid:
        flash(message, "danger")
        return render_template("signup.html")

    valid, message = Validator.validate_phone(phone)
    if not valid:
        flash(message, "danger")
        return render_template("signup.html")

    valid, message = Validator.validate_password(password)
    if not valid:
        flash(message, "danger")
        return render_template("signup.html")

    if password != confirm_password:
        flash("Passwords do not match.", "danger")
        return render_template("signup.html")

    # --------------------------------------------------
    # Username Already Exists
    # --------------------------------------------------

    if JSONManager.find_user(username):
        flash("Username already exists.", "warning")
        return render_template("signup.html")

    # --------------------------------------------------
    # Email Already Exists
    # --------------------------------------------------

    if email_exists(email):
        flash(
            "Email address already registered.",
            "warning"
        )

        return render_template("signup.html")

    # --------------------------------------------------
    # Phone Already Exists
    # --------------------------------------------------

    if phone_exists(phone):
        flash(
            "Mobile number already registered.",
            "warning"
        )

        return render_template("signup.html")
    # --------------------------------------------------
    # Create User
    # --------------------------------------------------

    new_user = {
        "user_id": str(uuid.uuid4()),
        "full_name": full_name,
        "username": username,
        "email": email,
        "phone": phone,
        "password": generate_password_hash(password),
        "role": "user",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Active"
    }

    JSONManager.add_user(new_user)

    flash(
        "Account created successfully. Please login.",
        "success"
    )

    return redirect(url_for("auth.login"))

# =============================================================================
# Login Route
# =============================================================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    User Login
    """

    # --------------------------------------------------
    # Already Logged In
    # --------------------------------------------------

    if session.get("logged_in"):

        if session.get("role") == "admin":
            return redirect(url_for("admin.dashboard"))

        return redirect(url_for("chatbot.chat"))

    # --------------------------------------------------
    # Show Login Page
    # --------------------------------------------------

    if request.method == "GET":
        return render_template("login.html")

    # --------------------------------------------------
    # Read Form Data
    # --------------------------------------------------

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    remember = request.form.get("remember")

    # --------------------------------------------------
    # Empty Validation
    # --------------------------------------------------

    if not username or not password:

        flash(
            "Please enter username and password.",
            "warning"
        )

        return render_template("login.html")

    # --------------------------------------------------
    # Find User
    # --------------------------------------------------

    user = get_user_by_username(username)

    if user is None:

        flash(
            "Invalid username or password.",
            "danger"
        )

        return render_template("login.html")

    # --------------------------------------------------
    # Check Account Status
    # --------------------------------------------------

    if user.get("status") != "Active":

        flash(
            "Your account has been deactivated.",
            "danger"
        )

        return render_template("login.html")

    # --------------------------------------------------
    # Verify Password
    # --------------------------------------------------

    if not verify_password(password, user["password"]):

        flash(
            "Invalid username or password.",
            "danger"
        )

        return render_template("login.html")

    # --------------------------------------------------
    # Login Success
    # --------------------------------------------------

    # Update Last Login
    last_login = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    JSONManager.update_user(
        username=user["username"],
        updated_data={
            "last_login": last_login
        }
    )

    # Create User Session
    login_user(user)

    # Store Current Login Time
    session["login_time"] = last_login

    # Remember Me
    if remember:
        session.permanent = True
    else:
        session.permanent = False

    flash(
        f"Welcome back, {user['full_name']}!",
        "success"
    )

    # --------------------------------------------------
    # Role Based Redirect
    # --------------------------------------------------

    if user["role"] == "admin":

        return redirect(
            url_for("admin.dashboard")
        )

    return redirect(
        url_for("chatbot.chat")
    )


# =============================================================================
# Forgot Password
# =============================================================================

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        # --------------------------------------------------
        # Get Email
        # --------------------------------------------------

        email = request.form.get("email", "").strip().lower()

        # --------------------------------------------------
        # Check Email Exists
        # --------------------------------------------------

        users = get_all_users()

        user = None

        for u in users:

            if u["email"].lower() == email:

                user = u
                break

        if user is None:

            flash(
                "Email address is not registered.",
                "danger"
            )

            return render_template("forgot_password.html")

        # --------------------------------------------------
        # Generate OTP
        # --------------------------------------------------

        otp = f"{random.randint(0, 999999):06d}"

        # --------------------------------------------------
        # Store OTP in Session
        # --------------------------------------------------

        session["otp"] = otp
        session["reset_email"] = email

        session["otp_expiry"] = (
                datetime.now() + timedelta(minutes=5)
        ).strftime("%Y-%m-%d %H:%M:%S")

        # TEMPORARY (Only for Testing)

        print("OTP =", otp)

        # --------------------------------------------------
        # Redirect
        # --------------------------------------------------

        return redirect(url_for("auth.verify_otp"))

    return render_template("forgot_password.html")

# =============================================================================
# Verify OTP
# =============================================================================

@auth_bp.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    """
    Verify Password Reset OTP.
    """

    # --------------------------------------------------
    # Check Reset Session Exists
    # --------------------------------------------------

    if "reset_email" not in session or "otp" not in session:

        flash(
            "Password reset session has expired. Please try again.",
            "warning"
        )

        return redirect(url_for("auth.forgot_password"))

    # --------------------------------------------------
    # Handle Form Submission
    # --------------------------------------------------

    if request.method == "POST":

        otp = (
            request.form.get("otp1", "") +
            request.form.get("otp2", "") +
            request.form.get("otp3", "") +
            request.form.get("otp4", "") +
            request.form.get("otp5", "") +
            request.form.get("otp6", "")
        )

        # --------------------------------------------------
        # Check OTP Length
        # --------------------------------------------------

        if len(otp) != 6 or not otp.isdigit():

            flash(
                "Please enter a valid 6-digit OTP.",
                "danger"
            )

            return render_template(
                "verify_otp.html",
                email=session.get("reset_email")
            )

        # --------------------------------------------------
        # Check OTP Expiry
        # --------------------------------------------------

        if "otp_expiry" in session:

            expiry = datetime.strptime(
                session["otp_expiry"],
                "%Y-%m-%d %H:%M:%S"
            )

            if datetime.now() > expiry:

                session.pop("otp", None)
                session.pop("otp_expiry", None)

                flash(
                    "OTP has expired. Please request a new OTP.",
                    "warning"
                )

                return redirect(url_for("auth.forgot_password"))

        # --------------------------------------------------
        # Verify OTP
        # --------------------------------------------------

        if otp != session.get("otp"):

            flash(
                "Invalid OTP.",
                "danger"
            )

            return render_template(
                "verify_otp.html",
                email=session.get("reset_email")
            )

        # --------------------------------------------------
        # OTP Verified Successfully
        # --------------------------------------------------

        session["otp_verified"] = True

        session.pop("otp", None)
        session.pop("otp_expiry", None)

        flash(
            "OTP verified successfully.",
            "success"
        )

        return redirect(url_for("auth.reset_password"))

    # --------------------------------------------------
    # Show Verify OTP Page
    # --------------------------------------------------

    return render_template(
        "verify_otp.html",
        email=session.get("reset_email")
    )


# =============================================================================
# Reset Password
# =============================================================================

@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    """
    Reset user password after successful OTP verification.
    """

    # --------------------------------------------------
    # User must verify OTP first
    # --------------------------------------------------

    if (
            "reset_email" not in session or
            not session.get("otp_verified")
    ):
        flash(
            "Please verify your OTP first.",
            "warning"
        )
        return redirect(url_for("auth.forgot_password"))

    if request.method == "GET":

        return render_template("reset_password.html")

    # --------------------------------------------------
    # Read Form Data
    # --------------------------------------------------

    password = request.form.get("password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    # --------------------------------------------------
    # Validate Password
    # --------------------------------------------------

    valid, message = Validator.validate_password(password)

    if not valid:

        flash(message, "danger")

        return render_template("reset_password.html")

    # --------------------------------------------------
    # Confirm Password
    # --------------------------------------------------

    if password != confirm_password:

        flash(
            "Passwords do not match.",
            "danger"
        )

        return render_template("reset_password.html")

    # --------------------------------------------------
    # Find User
    # --------------------------------------------------

    email = session["reset_email"]

    users = JSONManager.read_json(config.USERS_FILE)

    user_found = False

    for user in users:

        if user["email"].lower() == email.lower():

            user["password"] = hash_password(password)

            user["password_updated_at"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            user_found = True

            break

    # --------------------------------------------------
    # Save Updated User Data
    # --------------------------------------------------

    if not user_found:

        flash(
            "User account not found.",
            "danger"
        )

        return redirect(
            url_for("auth.forgot_password")
        )

    JSONManager.write_json(
        config.USERS_FILE,
        users
    )

    # --------------------------------------------------
    # Clear Reset Session
    # --------------------------------------------------

    session.pop("otp", None)
    session.pop("otp_verified", None)
    session.pop("reset_email", None)
    session.pop("otp_created_at", None)

    # --------------------------------------------------
    # Success
    # --------------------------------------------------

    flash(
        "Password reset successfully. Please login with your new password.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )


# =============================================================================
# Email Verification
# =============================================================================

# =============================================================================
# Email Verification
# =============================================================================

@auth_bp.route("/email-verification", methods=["GET"])
def email_verification():
    """
    Display the Email Verification page.
    """

    # --------------------------------------------
    # Check whether user email exists in session
    # --------------------------------------------

    email = session.get("verification_email")

    if not email:

        flash(
            "Verification session expired.",
            "warning"
        )

        return redirect(
            url_for("auth.signup")
        )

    # --------------------------------------------
    # Render Page
    # --------------------------------------------

    return render_template(
        "email_verification.html",
        email=email
    )

# =============================================================================
# Resend Verification Email
# =============================================================================

@auth_bp.route("/resend-verification", methods=["GET"])
def resend_verification():
    """
    Generate and resend a new email verification link.
    """

    # --------------------------------------------------
    # Check Verification Session
    # --------------------------------------------------

    email = session.get("verification_email")

    if not email:

        flash(
            "Verification session expired. Please register again.",
            "warning"
        )

        return redirect(
            url_for("auth.signup")
        )

    # --------------------------------------------------
    # Load Users
    # --------------------------------------------------

    users = JSONManager.read_json(config.USERS_FILE)

    user = None

    for u in users:

        if u["email"].lower() == email.lower():

            user = u

            break

    if user is None:

        flash(
            "User account not found.",
            "danger"
        )

        return redirect(
            url_for("auth.signup")
        )

    # --------------------------------------------------
    # Already Verified
    # --------------------------------------------------

    if user.get("email_verified"):

        flash(
            "Your email address is already verified.",
            "info"
        )

        return redirect(
            url_for("auth.login")
        )

    # --------------------------------------------------
    # Generate Verification Token
    # --------------------------------------------------

    verification_token = str(uuid.uuid4())

    user["verification_token"] = verification_token

    user["verification_sent_at"] = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # --------------------------------------------------
    # Save User Data
    # --------------------------------------------------

    JSONManager.write_json(
        config.USERS_FILE,
        users
    )

    # --------------------------------------------------
    # Send Email
    # --------------------------------------------------

    verification_link = url_for(
        "auth.verify_email",
        token=verification_token,
        _external=True
    )

    # TODO:
    # send_verification_email(
    #     email=email,
    #     verification_link=verification_link
    # )

    print("=" * 60)
    print("Verification Email")
    print("Recipient :", email)
    print("Link :", verification_link)
    print("=" * 60)

    # --------------------------------------------------
    # Success
    # --------------------------------------------------

    flash(
        "A new verification email has been sent.",
        "success"
    )

    return redirect(
        url_for("auth.email_verification")
    )

# =============================================================================
# Logout Route
# =============================================================================

@auth_bp.route("/logout")
@login_required
def logout():
    """
    Logout Current User
    """

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )