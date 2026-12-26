document.addEventListener("DOMContentLoaded", function () {
    const roleSelect = document.getElementById("roleSelect");
    const userInput = document.getElementById("userInput");
    const passInput = document.getElementById("passInput");
    const togglePassword = document.getElementById("togglePassword");

    if (roleSelect && userInput) {
        roleSelect.addEventListener("change", function () {
            if (this.value === "System Administrator") {
                userInput.placeholder = "Enter Admin Username (e.g. priyankabamne08)";
            } else if (this.value === "Donor") {
                userInput.placeholder = "Enter your registered Email address";
            } else {
                userInput.placeholder = "Enter your ID or Email";
            }
        });
    }

    if (togglePassword && passInput) {
        togglePassword.addEventListener("click", function () {
            const type = passInput.getAttribute("type") === "password" ? "text" : "password";
            passInput.setAttribute("type", type);
            this.textContent = type === "password" ? "⊘" : "◉";
        });
    }
});
