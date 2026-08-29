document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadPermission();

    }
);


/*
==================================================
GET URL PARAMETERS
==================================================
*/

function getParams() {

    const params =
        new URLSearchParams(
            window.location.search
        );

    return {

        studentId:
            params.get("student_id"),

        slipId:
            params.get("slip_id")

    };

}


/*
==================================================
LOAD PERMISSION
==================================================
*/

async function loadPermission() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href = "/";

        return;

    }


    const {
        studentId,
        slipId
    } = getParams();


    if (!studentId || !slipId) {

        showError(
            "Invalid permission slip."
        );

        return;

    }


    try {

        const response =
            await fetch(
                `/parent/permissions/${studentId}/${slipId}`,
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        if (!response.ok) {

            const error =
                await response.text();

            console.error(error);

            showError(
                "Unable to load this permission slip."
            );

            return;

        }


        const data =
            await response.json();


        console.log(
            "PERMISSION:",
            data
        );


        renderPermission(data);

    }

    catch (error) {

        console.error(
            "Failed to load permission:",
            error
        );

        showError(
            "Something went wrong while loading the permission slip."
        );

    }

}


/*
==================================================
RENDER PERMISSION
==================================================
*/

function renderPermission(data) {

    document.getElementById(
        "loading"
    ).style.display = "none";


    document.getElementById(
        "permissionContent"
    ).style.display = "block";


    /*
    ----------------------------------------------
    CHILD
    ----------------------------------------------
    */

    document.getElementById(
        "studentName"
    ).textContent =
        data.child_name || "Student";


    document.getElementById(
        "studentClass"
    ).textContent =
        data.class_name || "";


    /*
    ----------------------------------------------
    TEACHER
    ----------------------------------------------
    */

    document.getElementById(
        "teacherName"
    ).textContent =
        data.teacher_name || "Teacher";


    /*
    ----------------------------------------------
    CONTENT
    ----------------------------------------------
    */

    document.getElementById(
        "permissionText"
    ).textContent =
        data.content || "";


    /*
    ----------------------------------------------
    DATES
    ----------------------------------------------
    */

    document.getElementById(
        "createdAt"
    ).textContent =
        formatDate(data.posted_at);


    if (data.expiry_date) {

        document.getElementById(
            "expiry"
        ).textContent =
            formatDate(data.expiry_date);

    } else {

        document.getElementById(
            "expiryRow"
        ).style.display =
            "none";

    }


    /*
    ----------------------------------------------
    EXISTING RESPONSE
    ----------------------------------------------
    */

    if (data.response) {

        showExistingResponse(
            data.response,
            data.responded_at
        );

    }

}


/*
==================================================
SUBMIT RESPONSE
==================================================
*/

async function submitResponse(responseValue) {

    const token =
        localStorage.getItem(
            "access_token"
        );


    const {
        studentId,
        slipId
    } = getParams();


    if (!studentId || !slipId) {

        return;

    }


    const approveBtn =
        document.getElementById(
            "approveBtn"
        );


    const disapproveBtn =
        document.getElementById(
            "disapproveBtn"
        );


    approveBtn.disabled = true;

    disapproveBtn.disabled = true;


    try {

        const response =
            await fetch(
                "/parent/permissions/respond",
                {
                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json",

                        Authorization:
                            `Bearer ${token}`

                    },

                    body: JSON.stringify({

                        slip_id:
                            Number(slipId),

                        student_id:
                            Number(studentId),

                        response:
                            responseValue

                    })

                }
            );


        if (!response.ok) {

            const error =
                await response.text();

            console.error(error);

            alert(
                "Failed to submit your response."
            );

            approveBtn.disabled = false;

            disapproveBtn.disabled = false;

            return;

        }


        const data =
            await response.json();


        console.log(
            "PERMISSION RESPONSE:",
            data
        );


        showExistingResponse(
            responseValue,
            new Date().toISOString()
        );

    }

    catch (error) {

        console.error(
            error
        );

        alert(
            "Something went wrong."
        );

        approveBtn.disabled = false;

        disapproveBtn.disabled = false;

    }

}


/*
==================================================
SHOW EXISTING RESPONSE
==================================================
*/

function showExistingResponse(
    response,
    respondedAt
) {

    document.getElementById(
        "responseSection"
    ).style.display = "none";


    const existing =
        document.getElementById(
            "existingResponse"
        );


    existing.style.display =
        "block";


    document.getElementById(
        "responseText"
    ).textContent =
        response;


    document.getElementById(
        "respondedAt"
    ).textContent =
        respondedAt
            ? `Responded ${formatDate(respondedAt)}`
            : "";

}


/*
==================================================
DATE FORMAT
==================================================
*/

function formatDate(value) {

    if (!value) {

        return "—";

    }


    const date =
        new Date(value);


    if (Number.isNaN(date.getTime())) {

        return value;

    }


    return date.toLocaleDateString(
        undefined,
        {
            day: "numeric",
            month: "short",
            year: "numeric"
        }
    );

}


/*
==================================================
ERROR
==================================================
*/

function showError(message) {

    document.getElementById(
        "loading"
    ).style.display = "none";


    const error =
        document.getElementById(
            "error"
        );


    error.textContent =
        message;


    error.style.display =
        "block";

}


/*
==================================================
BACK
==================================================
*/

function goBack() {

    window.history.back();

}