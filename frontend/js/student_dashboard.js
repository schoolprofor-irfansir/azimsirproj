document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});

async function loadDashboard() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "/";
        return;
    }

    const response = await fetch("/student/dashboard", {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (!response.ok) {
        localStorage.removeItem("access_token");
        window.location.href = "/";
        return;
    }

    const data = await response.json();

    document.getElementById("studentName").innerText =
        `Welcome ${data.student_name}`;
}

function goToNotes() {

    window.location.href =
        "/static/student_notes.html";

}

function goToWorksheets() {

    window.location.href =
        "/static/student_worksheets.html";

}

function logout() {

    localStorage.removeItem("access_token");

    window.location.href = "/";

}