/*
==================================================
INITIAL LOAD
==================================================
*/

document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadStudents();
        loadClasses();

        toggleTarget();

    }
);


/*
==================================================
LOAD STUDENTS
==================================================
*/

async function loadStudents() {

    const token =
        localStorage.getItem(
            "access_token"
        );

    if (!token) {

        window.location.href = "/";

        return;

    }

    const select =
        document.getElementById(
            "studentSelect"
        );

    try {

        const response =
            await fetch(
                "/students",
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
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


        students.forEach(
            student => {

                const option =
                    document.createElement(
                        "option"
                    );

                option.value =
                    student.id;

                option.textContent =
                    `${student.full_name} (${student.roll_no})`;

                select.appendChild(
                    option
                );

            }
        );

    }

    catch (error) {

        console.error(
            "Failed to load students:",
            error
        );

    }

}


/*
==================================================
LOAD CLASSES
==================================================
*/

async function loadClasses() {

    const token =
        localStorage.getItem(
            "access_token"
        );

    if (!token) {

        window.location.href = "/";

        return;

    }

    const select =
        document.getElementById(
            "classSelect"
        );

    try {

        const response =
            await fetch(
                "/classes",
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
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


        classes.forEach(
            classroom => {

                const option =
                    document.createElement(
                        "option"
                    );

                option.value =
                    classroom.id;

                option.textContent =
                    classroom.class_name;

                select.appendChild(
                    option
                );

            }
        );

    }

    catch (error) {

        console.error(
            "Failed to load classes:",
            error
        );

    }

}


/*
==================================================
TOGGLE TARGET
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

    const token =
        localStorage.getItem(
            "access_token"
        );

    if (!token) {

        window.location.href = "/";

        return;

    }


    const targetType =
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


    const submitBtn =
        document.getElementById(
            "submitBtn"
        );


    const statusMessage =
        document.getElementById(
            "statusMessage"
        );


    if (!content) {

        statusMessage.textContent =
            "Please enter the permission details.";

        return;

    }


    if (!expiry) {

        statusMessage.textContent =
            "Please select an expiry date.";

        return;

    }


    let payload;


    if (targetType === "student") {

        const studentId =
            document.getElementById(
                "studentSelect"
            ).value;


        if (!studentId) {

            statusMessage.textContent =
                "Please select a student.";

            return;

        }


        payload = {

            for_class: false,

            target_student:
                Number(studentId),

            content: content,

            expiry: expiry

        };

    }

    else {

        const classId =
            document.getElementById(
                "classSelect"
            ).value;


        if (!classId) {

            statusMessage.textContent =
                "Please select a class.";

            return;

        }


        payload = {

            for_class: true,

            which_class:
                Number(classId),

            content: content,

            expiry: expiry

        };

    }


    submitBtn.disabled = true;

    submitBtn.textContent =
        "Sending...";

    statusMessage.textContent = "";


    try {

        const response =
            await fetch(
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
                        JSON.stringify(
                            payload
                        )
                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            statusMessage.textContent =
                result.detail ||
                "Failed to send permission slip.";

            submitBtn.disabled = false;

            submitBtn.textContent =
                "Send Permission Slip";

            return;

        }


        statusMessage.textContent =
            "Permission slip sent successfully.";

        statusMessage.classList.add(
            "success"
        );


        /*
        Reset form
        */

        document.getElementById(
            "permissionContent"
        ).value = "";

        document.getElementById(
            "expiryDate"
        ).value = "";

        document.getElementById(
            "studentSelect"
        ).value = "";

        document.getElementById(
            "classSelect"
        ).value = "";


    }

    catch (error) {

        console.error(
            "Failed to send permission slip:",
            error
        );

        statusMessage.textContent =
            "Something went wrong. Please try again.";

    }

    finally {

        submitBtn.disabled = false;

        submitBtn.textContent =
            "Send Permission Slip";

    }

}


/*
==================================================
BACK
==================================================
*/

function goBack() {

    window.history.back();

}