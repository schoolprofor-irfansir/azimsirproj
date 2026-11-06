document.addEventListener("DOMContentLoaded", loadDashboard);

async function loadDashboard() {

    const token = localStorage.getItem("access_token");

    const response = await fetch("/admin/dashboard", {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (!response.ok) {
        window.location.href = "/";
        return;
    }

    const data = await response.json();

    console.log(data.admin_name);
}

document
.getElementById("studentCard")
.addEventListener("click",()=>{

    window.location.href="/static/students.html";

});


document
.getElementById("studentsBtn")
.addEventListener("click",()=>{

    window.location.href="/static/students.html";

});


document
.getElementById("teachersBtn")
.addEventListener("click",()=>{

    window.location.href="/static/teachers.html";

});

document
.getElementById("teacherCard")
.addEventListener("click",()=>{

    window.location.href="/static/teachers.html";

});


document
.getElementById("parentsBtn")
.addEventListener("click",()=>{

    alert("Parent module coming soon.");

});


const canteenPanel =
    document.getElementById("canteenPanel");

const canteenForm =
    document.getElementById("canteenAdminForm");

const canteenMessage =
    document.getElementById("canteenMessage");

function showCanteenPanel() {

    canteenPanel.hidden = false;

    canteenMessage.textContent = "";

    canteenMessage.className = "";

    document
        .getElementById("canteenUsername")
        .focus();

}

function hideCanteenPanel() {

    canteenPanel.hidden = true;

}

function showCanteenMessage(text, kind) {

    canteenMessage.textContent = text;

    canteenMessage.className = kind;

}

document
.getElementById("canteenBtn")
.addEventListener("click", showCanteenPanel);

document
.getElementById("canteenCard")
.addEventListener("click", showCanteenPanel);

document
.getElementById("canteenCancelBtn")
.addEventListener("click", hideCanteenPanel);

canteenForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const token =
        localStorage.getItem("access_token");

    const username =
        document.getElementById("canteenUsername").value.trim();

    const password =
        document.getElementById("canteenPassword").value;

    if (!username) {

        showCanteenMessage(
            "Username is required.",
            "error"
        );

        return;

    }

    try {

        const response =
            await fetch("/admin/canteen-admins", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${token}`
                },
                body: JSON.stringify({ username, password })
            });

        if (!response.ok) {

            let detail = "Failed to create canteen admin.";

            try {

                const error = await response.json();

                if (typeof error.detail === "string") {

                    detail = error.detail;

                }

            } catch (_) {
                // keep default message
            }

            showCanteenMessage(detail, "error");

            return;

        }

        const data = await response.json();

        showCanteenMessage(
            data.message || "Canteen admin created successfully.",
            "success"
        );

        canteenForm.reset();

    } catch (error) {

        console.error(
            "Failed to create canteen admin:",
            error
        );

        showCanteenMessage(
            "Unable to reach the server. Please try again.",
            "error"
        );

    }

});


document
.getElementById("logoutBtn")
.addEventListener("click",()=>{

    window.location.href="/";

});