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

        }
        else {

            showTeacherView(data);

        }

    }
    catch (error) {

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
        "View notices and submit notice requests.";

    document.getElementById(
        "raiseNoticeBtn"
    ).style.display = "block";

    document.getElementById(
        "requestsSection"
    ).style.display = "none";

    /*
        Backend returns:

        requests: [
            {
                request_id,
                student_id,
                notice_content,
                requested_by,
                status,
                requested_at
            }
        ]
    */

    renderMyRequests(
        data.requests || []
    );

    renderPublished(
        data.published || []
    );

}


/* =========================
   SUPERVISOR VIEW
========================= */

function showSupervisorView(data) {

    document.getElementById(
        "pageSubtitle"
    ).innerText =
        "Review and publish notice requests.";

    document.getElementById(
        "raiseNoticeBtn"
    ).style.display = "none";

    document.getElementById(
        "myRequestsSection"
    ).style.display = "none";

    /*
        Currently your backend also returns
        requests for the supervisor.

        We filter them here to only show
        pending requests.
    */

    const pendingRequests =
        (data.requests || []).filter(
            request =>
                request.status === "PENDING"
        );

    renderRequests(
        pendingRequests
    );

    renderPublished(
        data.published || []
    );

}


/* =========================
   RAISE NOTICE
========================= */

async function showRaiseForm() {

    const form =
        document.getElementById("noticeForm");

    form.style.display = "block";

    await loadStudents();

}


function hideRaiseForm() {

    document.getElementById(
        "noticeForm"
    ).style.display = "none";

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
                Authorization: `Bearer ${token}`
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
   SUBMIT NOTICE REQUEST
========================= */

async function submitNotice() {

    const token =
        localStorage.getItem("access_token");

    const student =
        document.getElementById(
            "studentSelect"
        ).value;

    const content =
        document.getElementById(
            "noticeContent"
        ).value.trim();


    if (!student) {

        alert(
            "Please select a student."
        );

        return;
    }


    if (!content) {

        alert(
            "Please write a notice."
        );

        return;
    }


    const response =
        await fetch("/notices", {

            method: "POST",

            headers: {

                "Content-Type":
                    "application/json",

                Authorization:
                    `Bearer ${token}`

            },

            body: JSON.stringify({

                student_id:
                    Number(student),

                notice_content:
                    content

            })

        });


    if (response.ok) {

        alert(
            "Notice submitted for supervisor review."
        );

        document.getElementById(
            "noticeContent"
        ).value = "";

        hideRaiseForm();

        loadNotices();

    }
    else {

        const error =
            await response.text();

        console.error(error);

        alert(
            "Couldn't submit notice."
        );

    }

}


/* =========================
   MY REQUESTS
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


    requests.forEach(notice => {

        container.innerHTML += `

            <div class="notice-card">

                <div class="notice-top">

                    <h3>
                        Notice Request #${notice.request_id}
                    </h3>

                    <span
                        class="status ${notice.status.toLowerCase()}">

                        ${notice.status}

                    </span>

                </div>


                <p>
                    ${notice.notice_content}
                </p>


                <div class="notice-meta">

                    Student ID:
                    ${notice.student_id}

                    <br>

                    Submitted:
                    ${formatDate(
                        notice.requested_at
                    )}

                </div>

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

                No pending notice requests.

            </div>

        `;

        return;
    }


    container.innerHTML = "";


    requests.forEach(notice => {

        container.innerHTML += `

            <div class="notice-card">

                <div class="notice-top">

                    <h3>
                        Notice Request #${notice.request_id}
                    </h3>

                    <span class="status pending">

                        ${notice.status}

                    </span>

                </div>


                <p>
                    ${notice.notice_content}
                </p>


                <div class="notice-meta">

                    Student ID:
                    ${notice.student_id}

                    <br>

                    Requested by:
                    Teacher ID ${notice.requested_by}

                    <br>

                    Submitted:
                    ${formatDate(
                        notice.requested_at
                    )}

                </div>


                <div class="notice-actions">

                    <button
                        class="danger-btn"
                        onclick="
                            rejectNotice(
                                ${notice.request_id}
                            )
                        "
                    >
                        Reject
                    </button>


                    <button
                        class="primary-btn"
                        onclick="
                            publishNotice(
                                ${notice.request_id}
                            )
                        "
                    >
                        Publish Notice
                    </button>

                </div>

            </div>

        `;

    });

}


/* =========================
   PUBLISHED NOTICES
========================= */

function renderPublished(notices) {

    const container =
        document.getElementById(
            "publishedContainer"
        );


    if (notices.length === 0) {

        container.innerHTML = `

            <div class="empty">

                No published notices.

            </div>

        `;

        return;
    }


    container.innerHTML = "";


    notices.forEach(notice => {

        container.innerHTML += `

            <div class="notice-card published">

                <div class="notice-top">

                    <h3>
                        Notice
                    </h3>

                    <span
                        class="status published-status">

                        PUBLISHED

                    </span>

                </div>


                <p>
                    ${notice.notice_content}
                </p>


                <div class="notice-meta">

                    Notice ID:
                    ${notice.id}

                    <br>

                    Published by:
                    ${notice.published_by}

                    <br>

                    Published:
                    ${formatDate(
                        notice.published_at
                    )}

                </div>

            </div>

        `;

    });

}


/* =========================
   PUBLISH REQUEST
========================= */

async function publishNotice(requestId) {

    const token =
        localStorage.getItem("access_token");


    const confirmed =
        confirm(
            "Publish this notice?"
        );


    if (!confirmed) {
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

    }
    else {

        const error =
            await response.text();

        console.error(error);

        alert(
            "Couldn't publish notice."
        );

    }

}


/* =========================
   REJECT REQUEST
========================= */

async function rejectNotice(requestId) {

    const token =
        localStorage.getItem("access_token");


    const confirmed =
        confirm(
            "Reject this notice request?"
        );


    if (!confirmed) {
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
    }
    else {

        const error =
            await response.text();

        console.error(error);
        alert(
            "Couldn't reject notice."
        );

    }

}

function formatDate(date) {

    if (!date) {
        return "Unknown";
    }
    return new Date(date)
        .toLocaleDateString();
}