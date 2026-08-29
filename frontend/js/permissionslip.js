document.addEventListener("DOMContentLoaded", () => {

    checkTeacher();

    loadStudents();
    loadClasses();

});

function getToken() {

    return localStorage.getItem("access_token");

}

function checkTeacher() {

    const token = getToken();

    if (!token) {

        window.location.href =
            "/static/index.html";

        return false;

    }

    return true;

}

async function loadStudents() {

    const token = getToken();

    try {

        const response = await fetch(
            "/students",
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );


        if (!response.ok) {

            console.error(
                "Failed to load students:",
                await response.text()
            );

            return;

        }


        const students =
            await response.json();


        const select =
            document.getElementById(
                "studentSelect"
            );


        select.innerHTML = `
            <option value="">
                -- Select Student --
            </option>
        `;


        students.forEach(student => {

            const option =
                document.createElement("option");


            option.value =
                student.id;


            option.textContent =
                `${student.full_name} (Roll ${student.roll_no})`;


            select.appendChild(option);

        });

    }

    catch (error) {

        console.error(
            "Error loading students:",
            error
        );

    }

}


async function loadClasses() {

    const token = getToken();

    try {

        const response = await fetch(
            "/classes",
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );


        if (!response.ok) {

            console.error(
                "Failed to load classes:",
                await response.text()
            );

            return;

        }


        const classes =
            await response.json();


        const select =
            document.getElementById(
                "classSelect"
            );


        select.innerHTML = `
            <option value="">
                -- Select Class --
            </option>
        `;


        classes.forEach(classItem => {

            const option =
                document.createElement("option");


            option.value =
                classItem.id;


            option.textContent =
                classItem.class_name;


            select.appendChild(option);

        });

    }

    catch (error) {

        console.error(
            "Error loading classes:",
            error
        );

    }

}


/*
==================================================
TARGET TOGGLE
==================================================
*/

function toggleTarget() {

    const target =
        document.querySelector(
            'input[name="targetType"]:checked'
        ).value;


    const studentGroup =
        document.getElementById(
            "studentGroup"
        );


    const classGroup =
        document.getElementById(
            "classGroup"
        );


    if (target === "student") {

        studentGroup.classList.remove(
            "hidden"
        );

        classGroup.classList.add(
            "hidden"
        );

    }

    else {

        studentGroup.classList.add(
            "hidden"
        );

        classGroup.classList.remove(
            "hidden"
        );

    }

}


/*
==================================================
SUBMIT PERMISSION
==================================================
*/

async function submitPermission() {

    const token = getToken();

    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    const target =
        document.querySelector(
            'input[name="targetType"]:checked'
        ).value;


    const content =
        document.getElementById(
            "permissionContent"
        ).value.trim();


    const expiry =
        document.getElementById(
            "expiryDate"
        ).value;


    const studentSelect =
        document.getElementById(
            "studentSelect"
        );


    const classSelect =
        document.getElementById(
            "classSelect"
        );


    /*
    ------------------------------
    BASIC VALIDATION
    ------------------------------
    */

    if (!content) {

        showStatus(
            "Please enter the permission details.",
            true
        );

        return;

    }


    if (!expiry) {

        showStatus(
            "Please select an expiry date.",
            true
        );

        return;

    }


    /*
    ------------------------------
    BUILD REQUEST
    ------------------------------
    */

    let studentId = null;
    let classId = null;
    let forClass = false;


    if (target === "student") {

        studentId =
            studentSelect.value;


        if (!studentId) {

            showStatus(
                "Please select a student.",
                true
            );

            return;

        }

    }


    if (target === "class") {

        forClass = true;

        classId =
            classSelect.value;


        if (!classId) {

            showStatus(
                "Please select a class.",
                true
            );

            return;

        }

    }


    /*
    ------------------------------
    REQUEST BODY
    ------------------------------
    */

    const requestBody = {

        target_student:
            studentId
                ? Number(studentId)
                : null,

        content: content,

        for_class:
            forClass,

        which_class:
            classId
                ? Number(classId)
                : null,

        expiry:
            expiry

    };


    console.log(
        "PERMISSION REQUEST BODY:",
        requestBody
    );


    /*
    ------------------------------
    SEND
    ------------------------------
    */

    const submitButton =
        document.getElementById(
            "submitBtn"
        );


    submitButton.disabled = true;

    submitButton.innerText =
        "Sending...";


    try {

        const response = await fetch(
            "/permission-slips",
            {
                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json",

                    Authorization:
                        `Bearer ${token}`

                },

                body:
                    JSON.stringify(requestBody)

            }
        );


        if (!response.ok) {

            const error =
                await response.text();


            console.error(
                "Permission error:",
                error
            );


            showStatus(
                "Failed to send permission slip.",
                true
            );


            return;

        }


        const data =
            await response.json();


        console.log(
            "PERMISSION RESPONSE:",
            data
        );


        showStatus(
            "Permission slip sent successfully.",
            false
        );


        /*
        Clear form
        */

        document.getElementById(
            "permissionContent"
        ).value = "";


        document.getElementById(
            "expiryDate"
        ).value = "";


        studentSelect.value = "";

        classSelect.value = "";


    }

    catch (error) {

        console.error(
            "Permission request failed:",
            error
        );


        showStatus(
            "Something went wrong while sending the permission slip.",
            true
        );

    }

    finally {

        submitButton.disabled =
            false;

        submitButton.innerText =
            "Send Permission Slip";

    }

}


/*
==================================================
STATUS MESSAGE
==================================================
*/

function showStatus(message, isError) {

    const status =
        document.getElementById(
            "statusMessage"
        );


    status.textContent =
        message;


    status.classList.remove(
        "error",
        "success"
    );


    if (isError) {

        status.classList.add(
            "error"
        );

    }

    else {

        status.classList.add(
            "success"
        );

    }

}


/*
==================================================
BACK
==================================================
*/

function goBack() {

    window.location.href =
        "/static/teacher_dashboard.html";

}