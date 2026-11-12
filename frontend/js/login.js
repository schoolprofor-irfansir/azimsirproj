const loginForm = document.getElementById("loginForm");

const loginButton =
    document.getElementById("loginBtn");

const message =
    document.getElementById("message");

const roleButtons =
    document.querySelectorAll(".role-btn");


let selectedRole = "admin";


// =================================
// ROLE SELECTOR
// =================================

roleButtons.forEach(button => {

    button.addEventListener("click", () => {

        roleButtons.forEach(btn => {
            btn.classList.remove("active");
        });

        button.classList.add("active");

        selectedRole =
            button.dataset.role;

        message.innerText = "";

        message.className =
            "login-message";

    });

});


// =================================
// LOGIN
// =================================

loginForm.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();


        const username =
            document
                .getElementById("username")
                .value
                .trim();

        const password =
            document
                .getElementById("password")
                .value;


        // -----------------------------
        // BASIC VALIDATION
        // -----------------------------

        if (!username || !password) {

            message.innerText =
                "Please enter your username and password.";

            message.className =
                "login-message error";

            return;
        }


        // -----------------------------
        // LOADING STATE
        // -----------------------------

        loginButton.disabled = true;

        loginButton.innerText =
            "Signing in...";

        message.innerText = "";


        try {

            const response =
                await fetch("/login", {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        role: selectedRole,

                        username: username,

                        password: password

                    })

                });


            const data =
                await response.json();


            // -----------------------------
            // LOGIN FAILED
            // -----------------------------

            if (!response.ok) {

                message.innerText =
                    data.detail ||
                    data.message ||
                    "Invalid username or password.";

                message.className =
                    "login-message error";

                return;
            }


            // -----------------------------
            // NO TOKEN
            // -----------------------------

            if (!data.access_token) {

                message.innerText =
                    "Login failed. Please try again.";

                message.className =
                    "login-message error";

                return;
            }


            // -----------------------------
            // SAVE TOKEN
            // -----------------------------

            localStorage.setItem(
                "access_token",
                data.access_token
            );


            // -----------------------------
            // REDIRECT
            // -----------------------------

            const next =
                new URLSearchParams(
                    window.location.search
                ).get("next");

            if (next && next.startsWith("/")) {

                window.location.href =
                    next;

                return;

            }


            switch (data.role) {

                case "admin":

                    window.location.href =
                        "/static/admin_dashboard.html";

                    break;


                case "canteen_admin":

                    window.location.href =
                        "/static/canteen_management.html";

                    break;


                case "teacher":

                    window.location.href =
                        "/static/teacher_dashboard.html";

                    break;


                case "student":

                    window.location.href =
                        "/static/student_dashboard.html";

                    break;


                case "parent":

                    window.location.href =
                        "/static/parent_dashboard.html";

                    break;


                default:

                    localStorage.removeItem(
                        "access_token"
                    );

                    message.innerText =
                        "Unknown account role.";

                    message.className =
                        "login-message error";

            }


        } catch (error) {

            console.error(
                "Login error:",
                error
            );

            message.innerText =
                "Unable to connect to the server.";

            message.className =
                "login-message error";


        } finally {

            loginButton.disabled = false;

            loginButton.innerText =
                "Sign in";

        }

    }
);