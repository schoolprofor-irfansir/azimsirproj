document.addEventListener("DOMContentLoaded", () => {

    loadNotices();

});


async function loadNotices() {

    const token =
        localStorage.getItem("access_token");

    if (!token) {

        window.location.href =
            "/static/index.html";

        return;
    }

    const studentId =
        localStorage.getItem("student_id");

    if (!studentId) {

        document.getElementById(
            "noticesContainer"
        ).innerHTML = `

            <div class="empty">

                <h3>No student selected</h3>

            </div>

        `;

        return;
    }

    try {
        const response =
            await fetch(
                `/parent/notices/${studentId}`,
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

            document.getElementById(
                "noticesContainer"
            ).innerHTML = `

                <div class="empty">

                    Couldn't load notices.

                </div>

            `;

            return;
        }

        const data =
            await response.json();

        console.log(
            "PARENT NOTICE RESPONSE:",
            data
        );

        renderNotices(data);

    } catch (error) {

        console.error(
            "Failed to load notices:",
            error
        );

    }

}
/* =========================
   RENDER NOTICES
========================= */
function renderNotices(notices) {

    const container =
        document.getElementById(
            "noticesContainer"
        );


    if (notices.length === 0) {

        container.innerHTML = `

            <div class="empty">

                <h3>No Notices</h3>

                <p>
                    There are currently no notices
                    for this student.
                </p>

            </div>

        `;

        return;
    }

    container.innerHTML = "";

    notices.forEach(notice => {

        container.innerHTML += `

            <div class="notice-card">

                <div class="notice-top">

                    <h3>
                        Notice
                    </h3>

                    <span class="notice-date">

                        ${formatDate(
                            notice.notice_date
                        )}

                    </span>

                </div>

                <div class="notice-content">

                    ${notice.notice_content}

                </div>

                <div class="notice-meta">

                    Published by:
                    ${notice.teacher_name}

                </div>

                <!-- Parent Response -->

                <div class="parent-response">

                    <label>
                        Your Response
                    </label>

                    <textarea
                        id="comment-${notice.notice_id}"
                        placeholder="Write a response to this notice..."
                    ></textarea>

                    <button
                        class="primary-btn"
                        onclick="
                            submitNoticeResponse(
                                ${notice.notice_id}
                            )
                        "
                    >
                        Submit Response
                    </button>

                </div>

            </div>

        `;

    });

}
/* =========================
   SUBMIT RESPONSE
========================= */
async function submitNoticeResponse(noticeId) {

    console.log("NOTICE ID RECEIVED:", noticeId);

    const token =
        localStorage.getItem("access_token");

    const studentId =
        localStorage.getItem("student_id");

    const textarea =
        document.getElementById(
            `comment-${noticeId}`
        );

    const comment =
        textarea.value.trim();

    if (!comment) {

        alert(
            "Please write a response."
        );

        return;
    }

    const response =
        await fetch(
            "/parent/notices/respond",
            {

                method: "POST",
                headers: {

                    "Content-Type":
                        "application/json",

                    Authorization:
                        `Bearer ${token}`

                },
                body: JSON.stringify({

                    notice_id:
                        noticeId,

                    student_id:
                        Number(studentId),

                    parent_comment:
                        comment

                })

            }
        );

    if (response.ok) {

        alert(
            "Response submitted successfully."
        );

        textarea.value = "";

    } else {

        console.error(
            await response.text()
        );

        alert(
            "Couldn't submit your response."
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
/* =========================
   BACK
========================= */
function goBack() {

    window.location.href =
        "/static/which_child.html";

}