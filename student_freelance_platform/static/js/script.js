console.log("App Loaded");
// EMAIL VALIDATION
function checkEmail() {
    let email = document.getElementById("email").value;
    let msg = document.getElementById("email-msg");

    if (email.includes("@")) {
        msg.innerHTML = "✅ Valid Email";
        msg.style.color = "green";
    } else {
        msg.innerHTML = "❌ Invalid Email";
        msg.style.color = "red";
    }
}

// PASSWORD STRENGTH
function checkPassword() {
    let pass = document.getElementById("password").value;
    let bar = document.getElementById("strength-bar");

    if (pass.length < 4) {
        bar.style.width = "25%";
        bar.style.background = "red";
    } else if (pass.length < 8) {
        bar.style.width = "60%";
        bar.style.background = "orange";
    } else {
        bar.style.width = "100%";
        bar.style.background = "green";
    }
}

// FINAL VALIDATION
function validateForm() {
    let email = document.getElementById("email").value;
    let password = document.getElementById("password").value;

    if (!email.includes("@")) {
        alert("Invalid Email!");
        return false;
    }

    if (password.length < 4) {
        alert("Password too weak!");
        return false;
    }

    return true;
}
function toggleDarkMode() {
    document.body.classList.toggle("dark");
}