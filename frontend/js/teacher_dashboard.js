document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadTeacher();
        loadParentActions();

    }
);


/* =========================
   TEACHER
========================= */

function loadTeacher() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    /*
        For now we don't need to call
        the backend just to render the
        dashboard.

        Later this can load the
        teacher name and dashboard
        metrics from an API.
    */

    const teacherName =
        localStorage.getItem(
            "teacher_name"
        );


    if (teacherName) {

        document.getElementById(
            "teacherName"
        ).innerText =
            `Good morning, ${teacherName}`;

    }

}

async function loadParentActions() {

    const token =
        localStorage.getItem("access_token");

    try {

        const response =
            await fetch(
                "/teacher/dashboard/actions",
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );

        if (!response.ok) {

            console.error(
                await response.text()
            );

            return;

        }

        const actions =
            await response.json();

        document.getElementById(
            "parentActionsCount"
        ).innerText =
            actions.length;

    }

    catch (error) {

        console.error(
            "Failed to load parent actions:",
            error
        );

    }

}

/* =========================
   YOUR CLASSES
========================= */

function openYourClasses() {

    window.location.href =
        "/static/your_classes.html";

}


/* =========================
   QUICK ACTIONS
========================= */

function createWorksheet() {

    alert(
        "Create Worksheet will be connected here."
    );

}


function gradeAssignment() {

    alert(
        "Grade Assignment will be connected here."
    );

}


function sendNote() {

    /*
        Eventually this will lead
        to your notice system.
    */

    window.location.href =
        "/static/notices.html";

}


function openPermission() {

    window.location.href = 
        "/static/permissionslip.html"

}


function assignWorksheet() {

    window.location.href = 
    "/static/assign_worksheets.html"

}


/* =========================
   TODAY'S CLASSES
========================= */

function openClass() {

    alert(
        "Class session will be connected here."
    );

}


/* =========================
   HEADER
========================= */

function openNotifications() {

    alert(
        "Notifications will be connected here."
    );

}


function openProfile() {

    alert(
        "Profile will be connected here."
    );

}

function openParentResponses() {

    window.location.href =
        "/static/parent_responses.html";

}