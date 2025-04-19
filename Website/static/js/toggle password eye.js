document.addEventListener("DOMContentLoaded", () => {
    const togglePassword = document.querySelector("#togglePassword");
    const passwordField = document.querySelector("#Password");

    if (togglePassword && passwordField) {
        togglePassword.addEventListener("click", () => {
            // Toggle the type attribute
            const type = passwordField.getAttribute("type") === "password" ? "text" : "password";
            passwordField.setAttribute("type", type);

            // Toggle the eye icon
            togglePassword.classList.toggle("bx-show");
            togglePassword.classList.toggle("bx-hide");
        });
    }
});