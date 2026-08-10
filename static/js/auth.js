/*
===============================================================================
 SmartEnrollAI
 AI Registration Assistant
-------------------------------------------------------------------------------
 File        : auth.js
 Description : Authentication JavaScript
               - Password Toggle
               - Password Strength
               - Password Match
               - Auto Focus
               - Auto Hide Alerts
               - Button Loading
               - Form Validation
               - Disable Multiple Submit
               - Smooth UX

 Author      : Himanshu Chavda
===============================================================================
*/

document.addEventListener("DOMContentLoaded", () => {

    initializePasswordToggle();

    initializeConfirmPasswordToggle();

    initializePasswordStrength();

    initializePasswordMatch();

    initializeFormValidation();

    initializeLoadingButtons();

    initializeAlertAutoHide();

    initializeAutoFocus();

});


// ============================================================================
// Auto Focus
// ============================================================================

function initializeAutoFocus() {

    const username =
        document.getElementById("username");

    const fullname =
        document.getElementById("full_name");

    if (fullname) {

        fullname.focus();

    }
    else if (username) {

        username.focus();

    }

}


// ============================================================================
// Password Toggle
// ============================================================================

function initializePasswordToggle() {

    const password =
        document.getElementById("password");

    const button =
        document.getElementById("togglePassword");

    if (!password || !button)
        return;

    button.addEventListener("click", () => {

        const icon = button.querySelector("i");

        if (password.type === "password") {

            password.type = "text";

            icon.classList.remove("bi-eye-fill");

            icon.classList.add("bi-eye-slash-fill");

        }

        else {

            password.type = "password";

            icon.classList.remove("bi-eye-slash-fill");

            icon.classList.add("bi-eye-fill");

        }

    });

}



// ============================================================================
// Confirm Password Toggle
// ============================================================================

function initializeConfirmPasswordToggle() {

    const password =
        document.getElementById("confirm_password");

    const button =
        document.getElementById("toggleConfirmPassword");

    if (!password || !button)
        return;

    button.addEventListener("click", () => {

        const icon = button.querySelector("i");

        if (password.type === "password") {

            password.type = "text";

            icon.classList.remove("bi-eye-fill");

            icon.classList.add("bi-eye-slash-fill");

        }

        else {

            password.type = "password";

            icon.classList.remove("bi-eye-slash-fill");

            icon.classList.add("bi-eye-fill");

        }

    });

}



// ============================================================================
// Password Strength
// ============================================================================

function initializePasswordStrength() {

    const password =
        document.getElementById("password");

    const strength =
        document.getElementById("passwordStrength");

    if (!password || !strength)
        return;

    password.addEventListener("input", () => {

        const value = password.value;

        let score = 0;

        if (value.length >= 8)
            score++;

        if (/[A-Z]/.test(value))
            score++;

        if (/[a-z]/.test(value))
            score++;

        if (/[0-9]/.test(value))
            score++;

        if (/[^A-Za-z0-9]/.test(value))
            score++;

        if (score <= 2) {

            strength.textContent = "Weak Password";

            strength.className = "form-text text-danger";

        }

        else if (score === 3 || score === 4) {

            strength.textContent = "Medium Password";

            strength.className = "form-text text-warning";

        }

        else {

            strength.textContent = "Strong Password";

            strength.className = "form-text text-success";

        }

    });

}



// ============================================================================
// Password Match
// ============================================================================

function initializePasswordMatch() {

    const password =
        document.getElementById("password");

    const confirm =
        document.getElementById("confirm_password");

    const message =
        document.getElementById("passwordMatch");

    if (!password || !confirm || !message)
        return;

    function validate() {

        if (confirm.value === "") {

            message.textContent =
                "Re-enter the same password.";

            message.className =
                "form-text";

            return;

        }

        if (password.value === confirm.value) {

            message.textContent =
                "Passwords match.";

            message.className =
                "form-text text-success";

        }

        else {

            message.textContent =
                "Passwords do not match.";

            message.className =
                "form-text text-danger";

        }

    }

    password.addEventListener("keyup", validate);

    confirm.addEventListener("keyup", validate);

}



// ============================================================================
// Form Validation
// ============================================================================

function initializeFormValidation() {

    document.querySelectorAll("form").forEach(form => {

        form.addEventListener("submit", function(e) {

            if (!form.checkValidity()) {

                e.preventDefault();

                e.stopPropagation();

            }

            form.classList.add("was-validated");

        });

    });

}



// ============================================================================
// Loading Button
// ============================================================================

function initializeLoadingButtons() {

    document.querySelectorAll("form").forEach(form => {

        form.addEventListener("submit", function() {

            if (!form.checkValidity())
                return;

            const button =
                form.querySelector("button[type='submit']");

            if (!button)
                return;

            button.disabled = true;

            button.innerHTML =
                '<span class="spinner-border spinner-border-sm me-2"></span>Please Wait...';

        });

    });

}



// ============================================================================
// Auto Hide Alerts
// ============================================================================

function initializeAlertAutoHide() {

    setTimeout(() => {

        document.querySelectorAll(".alert").forEach(alert => {

            alert.classList.remove("show");

            alert.classList.add("fade");

        });

    }, 5000);

}