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

function goToNotes(){

    localStorage.setItem(
        "subjects_destination",
        "notes"
    );

    window.location.href =
        "/static/subjects.html";

}

function goToWorksheets(){

    localStorage.setItem(
        "subjects_destination",
        "worksheets"
    );

    window.location.href =
        "/static/subject_worksheets.html";

}

function goToAssignments(){

    localStorage.setItem(
        "subjects_destination",
        "assignments"
    );

    window.location.href =
        "/static/subjects.html";

}

function logout() {

    localStorage.removeItem("access_token");

    window.location.href = "/";

}