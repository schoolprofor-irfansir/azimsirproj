document.addEventListener("DOMContentLoaded", () => {

    loadNotices();

});


/* =========================
   LOAD NOTICES
========================= */

async function loadNotices() {

    const token =
        localStorage.getItem("access_token");


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    try {

        const response =
            await fetch("/notices", {

                headers: {

                    Authorization:
                        `Bearer ${token}`

                }

            });


        if (!response.ok) {

            console.log(
                await response.text()
            );

            return;

        }


        const data =
            await response.json();


        console.log(
            "NOTICE RESPONSE:",
            data
        );


        if (data.role === "supervisor") {

            showSupervisorView(data);

        } else {

            showTeacherView(data);

        }


    } catch (error) {

        console.error(
            "Failed to load notices:",
            error
        );

    }

}


/* =========================
   TEACHER VIEW
========================= */

function showTeacherView(data) {

    document.getElementById(
        "pageSubtitle"
    ).innerText =
        "View and publish your notices.";


    document.getElementById(
        "raiseNoticeBtn"
    ).style.display = "block";


    /*
        We don't need the supervisor
        request section for teachers.
    */

    const requestsSection =
        document.getElementById(
            "requestsSection"
        );


    if (requestsSection) {

        requestsSection.style.display =
            "none";

    }


    /*
        We also don't use the old
        My Requests wording anymore.
    */

    const myRequestsSection =
        document.getElementById(
            "myRequestsSection"
        );


    if (myRequestsSection) {

        myRequestsSection.style.display =
            "block";

    }


    renderMyRequests(
        data.requests || []
    );

}


/* =========================
   SUPERVISOR VIEW
========================= */

/*
    Approval has been removed from
    the notice workflow.

    Keep this function only so the
    frontend does not break if a
    supervisor ever opens /notices.

    Supervisors simply don't get
    the teacher publishing UI.
*/

function showSupervisorView(data) {

    document.getElementById(
        "pageSubtitle"
    ).innerText =
        "Notice management.";


    const raiseButton =
        document.getElementById(
            "raiseNoticeBtn"
        );


    if (raiseButton) {

        raiseButton.style.display =
            "none";

    }


    const requestsSection =
        document.getElementById(
            "requestsSection"
        );


    if (requestsSection) {

        requestsSection.style.display =
            "none";

    }


    const myRequestsSection =
        document.getElementById(
            "myRequestsSection"
        );


    if (myRequestsSection) {

        myRequestsSection.style.display =
            "none";

    }


    /*
        There is no longer a supervisor
        approval interface.
    */

    const publishedSection =
        document.getElementById(
            "publishedSection"
        );


    if (publishedSection) {

        publishedSection.style.display =
            "none";

    }

}


/* =========================
   TEACHER NOTICE HISTORY
========================= */

function renderMyRequests(requests) {

    const container =
        document.getElementById(
            "myRequestsContainer"
        );


    if (!container) {

        console.error(
            "myRequestsContainer not found in HTML"
        );

        return;

    }


    if (requests.length === 0) {

        container.innerHTML = `

            <div class="empty">

                You haven't published any notices yet.

            </div>

        `;

        return;

    }


    container.innerHTML = "";


    requests.forEach(request => {

        let targetText;


        if (request.for_class) {

            targetText =
                `Entire Class — Class ID ${request.class_id}`;

        } else {

            targetText =
                `Student ID ${request.student_id}`;

        }


        container.innerHTML += `

            <div class="notice-card">

                <div class="notice-top">

                    <h3>
                        Notice #${request.request_id}
                    </h3>

                    <span
                        class="status ${request.status.toLowerCase()}">

                        ${request.status}

                    </span>

                </div>


                <p>

                    ${request.notice_content}

                </p>


                <div class="notice-meta">

                    ${targetText}

                    <br>

                    Published:
                    ${formatDate(
                        request.requested_at
                    )}

                </div>


                ${
                    request.status === "PUBLISHED"
                    ? `

                        <div class="notice-actions">

                            <button
                                class="primary-btn"
                                onclick="
                                    viewComments(
                                        ${request.request_id}
                                    )
                                "
                            >

                                Parent Comments

                            </button>

                        </div>

                    `
                    : ""
                }

            </div>

        `;

    });

}


/* =========================
   RAISE NOTICE FORM
========================= */

async function showRaiseForm() {

    const form =
        document.getElementById(
            "noticeForm"
        );


    if (!form) {

        console.error(
            "noticeForm not found."
        );

        return;

    }


    form.style.display =
        "block";


    /*
        Default to individual student
    */

    const studentRadio =
        document.querySelector(
            'input[name="noticeType"][value="student"]'
        );


    if (studentRadio) {

        studentRadio.checked =
            true;

    }


    toggleNoticeTarget();


    await loadStudents();

    await loadClasses();

}


/* =========================
   HIDE NOTICE FORM
========================= */

function hideRaiseForm() {

    const form =
        document.getElementById(
            "noticeForm"
        );


    if (form) {

        form.style.display =
            "none";

    }

}


/* =========================
   TOGGLE STUDENT / CLASS
========================= */

function toggleNoticeTarget() {

    const type =
        document.querySelector(
            'input[name="noticeType"]:checked'
        )?.value;


    const studentGroup =
        document.getElementById(
            "studentGroup"
        );


    const classGroup =
        document.getElementById(
            "classGroup"
        );


    if (!studentGroup || !classGroup) {

        return;

    }


    if (type === "class") {

        studentGroup.style.display =
            "none";

        classGroup.style.display =
            "block";

    } else {

        studentGroup.style.display =
            "block";

        classGroup.style.display =
            "none";

    }

}


/* =========================
   LOAD STUDENTS
========================= */

async function loadStudents() {

    const token =
        localStorage.getItem(
            "access_token"
        );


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
            "Failed to load students"
        );

        return;

    }


    const students =
        await response.json();


    const select =
        document.getElementById(
            "studentSelect"
        );


    if (!select) {

        return;

    }


    select.innerHTML = `

        <option value="">

            -- Select Student --

        </option>

    `;


    students.forEach(student => {

        select.innerHTML += `

            <option value="${student.id}">

                ${student.full_name}

            </option>

        `;

    });

}


/* =========================
   LOAD CLASSES
========================= */

async function loadClasses() {

    const token =
        localStorage.getItem(
            "access_token"
        );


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
            "Failed to load classes"
        );

        return;

    }


    const classes =
        await response.json();


    const select =
        document.getElementById(
            "classSelect"
        );


    if (!select) {

        return;

    }


    select.innerHTML = `

        <option value="">

            -- Select Class --

        </option>

    `;


    classes.forEach(cls => {

        select.innerHTML += `

            <option value="${cls.id}">

                ${cls.class_name}

            </option>

        `;

    });

}


/* =========================
   SUBMIT NOTICE
========================= */

async function submitNotice() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    const type =
        document.querySelector(
            'input[name="noticeType"]:checked'
        )?.value;


    const content =
        document.getElementById(
            "noticeContent"
        ).value.trim();


    if (!content) {

        alert(
            "Please write a notice."
        );

        return;

    }


    let body;


    /* =========================
       INDIVIDUAL STUDENT
    ========================= */

    if (type === "student") {

        const student =
            document.getElementById(
                "studentSelect"
            ).value;


        if (!student) {

            alert(
                "Please select a student."
            );

            return;

        }


        body = {

            student_id:
                Number(student),

            notice_content:
                content,

            for_class:
                false,

            which_class:
                null

        };

    }


    /* =========================
       ENTIRE CLASS
    ========================= */

    else {

        const classId =
            document.getElementById(
                "classSelect"
            ).value;


        if (!classId) {

            alert(
                "Please select a class."
            );

            return;

        }


        body = {

            student_id:
                null,

            notice_content:
                content,

            for_class:
                true,

            which_class:
                Number(classId)

        };

    }


    console.log(
        "NOTICE REQUEST BODY:",
        body
    );


    const response =
        await fetch(
            "/notices",
            {

                method:
                    "POST",

                headers: {

                    "Content-Type":
                        "application/json",

                    Authorization:
                        `Bearer ${token}`

                },

                body:
                    JSON.stringify(body)

            }
        );


    if (response.ok) {

        alert(
            "Notice published successfully."
        );


        document.getElementById(
            "noticeContent"
        ).value = "";


        hideRaiseForm();


        loadNotices();


    } else {

        console.error(
            await response.text()
        );


        alert(
            "Couldn't publish notice."
        );

    }

}


/* =========================
   VIEW PARENT COMMENTS
========================= */

function viewComments(requestId) {

    if (!requestId) {

        console.error(
            "No notice request ID provided."
        );

        return;

    }


    window.location.href =
        `/static/notice_comments.html?request_id=${requestId}`;

}


/* =========================
   DATE
========================= */

function formatDate(date) {

    if (!date) {

        return "Unknown";

    }


    return new Date(date)
        .toLocaleString();

}