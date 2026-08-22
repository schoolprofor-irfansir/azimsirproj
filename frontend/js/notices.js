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
        window.location.href = "/static/index.html";
        return;
    }

    try {

        const response = await fetch("/notices", {

            headers: {
                Authorization: `Bearer ${token}`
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

        console.log("NOTICE RESPONSE:", data);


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
        "View and raise notice requests.";

    document.getElementById(
        "raiseNoticeBtn"
    ).style.display = "block";

    document.getElementById(
        "requestsSection"
    ).style.display = "none";


    renderMyRequests(
        data.requests || []
    );

}


/* =========================
   SUPERVISOR VIEW
========================= */

function showSupervisorView(data) {

    document.getElementById(
        "pageSubtitle"
    ).innerText =
        "Review notice requests.";

    document.getElementById(
        "raiseNoticeBtn"
    ).style.display = "none";

    document.getElementById(
        "myRequestsSection"
    ).style.display = "none";


    renderRequests(
        data.requests || []
    );

}


/* =========================
   TEACHER REQUESTS
========================= */

function renderMyRequests(requests) {

    const container =
        document.getElementById(
            "myRequestsContainer"
        );

    if (requests.length === 0) {

        container.innerHTML = `

            <div class="empty">

                You haven't raised any notices yet.

            </div>

        `;

        return;
    }

    container.innerHTML = "";

    requests.forEach(request => {

        let targetText;


        if (request.for_class) {

            targetText =
                `Class ID: ${request.class_id}`;

        } else {

            targetText =
                `Student ID: ${request.student_id}`;

        }


        container.innerHTML += `

            <div class="notice-card">

                <div class="notice-top">

                    <h3>
                        Request #${request.request_id}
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

                    Requested:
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
                                onclick="viewComments()"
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
   SUPERVISOR REQUESTS
========================= */
function renderRequests(requests) {

    const container =
        document.getElementById(
            "requestsContainer"
        );

    if (requests.length === 0) {

        container.innerHTML = `

            <div class="empty">

                No notice requests.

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
                        Request #${request.request_id}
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

                    Target:
                    ${targetText}

                    <br>

                    Requested by:
                    Teacher ID ${request.requested_by}

                    <br>

                    Requested:
                    ${formatDate(
                        request.requested_at
                    )}

                </div>

                <div class="notice-actions">

                    <button
                        class="danger-btn"
                        onclick="
                            rejectNotice(
                                ${request.request_id}
                            )
                        "
                    >
                        Reject
                    </button>


                    <button
                        class="primary-btn"
                        onclick="
                            publishNotice(
                                ${request.request_id}
                            )
                        "
                    >
                        Publish
                    </button>

                </div>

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

    form.style.display = "block";


    /*
        Default to individual student
    */

    const studentRadio =
        document.querySelector(
            'input[name="noticeType"][value="student"]'
        );

    if (studentRadio) {
        studentRadio.checked = true;
    }


    toggleNoticeTarget();


    await loadStudents();

    await loadClasses();

}


function hideRaiseForm() {

    document.getElementById(
        "noticeForm"
    ).style.display = "none";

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

    if (type === "class") {

        studentGroup.style.display = "none";

        classGroup.style.display = "block";

    } else {
        studentGroup.style.display = "block";

        classGroup.style.display = "none";
    }

}
/* =========================
   LOAD STUDENTS
========================= */
async function loadStudents() {

    const token =
        localStorage.getItem("access_token");

    const response =
        await fetch("/students", {

            headers: {
                Authorization:
                    `Bearer ${token}`
            }

        });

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
        localStorage.getItem("access_token");

    const response =
        await fetch("/classes", {

            headers: {
                Authorization:
                    `Bearer ${token}`
            }

        });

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
   SUBMIT REQUEST
========================= */
async function submitNotice() {

    const token =
        localStorage.getItem("access_token");


    const type =
        document.querySelector(
            'input[name="noticeType"]:checked'
        )?.value;

    const content =
        document.getElementById(
            "noticeContent"
        ).value.trim();

    if (!content) {
        alert("Please write a notice.");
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
        await fetch("/notices", {

            method: "POST",

            headers: {

                "Content-Type":
                    "application/json",

                Authorization:
                    `Bearer ${token}`

            },

            body:
                JSON.stringify(body)

        });


    if (response.ok) {

        alert(
            "Notice request submitted."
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
            "Couldn't submit notice request."
        );

    }

}


/* =========================
   PUBLISH
========================= */

async function publishNotice(requestId) {

    const token =
        localStorage.getItem("access_token");


    if (!confirm(
        "Publish this notice?"
    )) {

        return;
    }


    const response =
        await fetch(
            `/notices/${requestId}/publish`,
            {

                method: "POST",

                headers: {

                    Authorization:
                        `Bearer ${token}`

                }

            }
        );


    if (response.ok) {

        alert(
            "Notice published."
        );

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
   REJECT
========================= */
async function rejectNotice(requestId) {

    const token =
        localStorage.getItem("access_token");

    if (!confirm(
        "Reject this notice request?"
    )) {

        return;
    }

    const response =
        await fetch(
            `/notices/${requestId}/reject`,
            {

                method: "POST",

                headers: {

                    Authorization:
                        `Bearer ${token}`

                }

            }
        );

    if (response.ok) {

        alert(
            "Notice request rejected."
        );

        loadNotices();

    } else {

        console.error(
            await response.text()
        );

        alert(
            "Couldn't reject request."
        );

    }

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

function viewComments() {

    window.location.href =
        "/static/notice_comments.html";

}