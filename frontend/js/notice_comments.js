document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadComments();

    }
);


/* =========================
   LOAD COMMENTS
========================= */

async function loadComments() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    const container =
        document.getElementById(
            "commentsContainer"
        );


    try {

        const response =
            await fetch(
                "/notices/comments",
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

            container.innerHTML = `

                <div class="empty">

                    <h3>
                        Couldn't load comments
                    </h3>

                    <p>
                        Please try again later.
                    </p>

                </div>

            `;

            return;

        }


        const comments =
            await response.json();


        console.log(
            "COMMENTS RESPONSE:",
            comments
        );


        renderComments(
            comments
        );


    } catch (error) {

        console.error(
            "Failed to load comments:",
            error
        );


        container.innerHTML = `

            <div class="empty">

                <h3>
                    Something went wrong
                </h3>

                <p>
                    Couldn't connect to the server.
                </p>

            </div>

        `;

    }

}


/* =========================
   RENDER COMMENTS
========================= */

function renderComments(
    comments
) {

    const container =
        document.getElementById(
            "commentsContainer"
        );


    if (
        !comments ||
        comments.length === 0
    ) {

        container.innerHTML = `

            <div class="empty">

                <h3>
                    No Parent Comments
                </h3>

                <p>
                    Parents haven't responded
                    to your notices yet.
                </p>

            </div>

        `;

        return;

    }


    container.innerHTML = "";


    comments.forEach(
        comment => {

            container.innerHTML += `

                <div class="comment-card">

                    <div class="comment-top">

                        <div>

                            <h3>
                                ${escapeHtml(
                                    comment.parent
                                )}
                            </h3>

                            <span class="student-name">

                                Student:
                                ${escapeHtml(
                                    comment.student
                                )}

                            </span>

                        </div>


                        <span class="comment-date">

                            ${formatDate(
                                comment.commented_at
                            )}

                        </span>

                    </div>


                    <div class="notice-reference">

                        Notice #${comment.notice_id}

                    </div>


                    <div class="comment-content">

                        ${escapeHtml(
                            comment.comment_content
                        )}

                    </div>

                </div>

            `;

        }
    );

}


/* =========================
   DATE
========================= */

function formatDate(
    date
) {

    if (!date) {

        return "Unknown";

    }


    return new Date(date)
        .toLocaleString();

}


/* =========================
   BASIC HTML ESCAPING
========================= */

function escapeHtml(
    value
) {

    if (!value) {

        return "";

    }


    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}


/* =========================
   BACK
========================= */

function goBack() {

    window.location.href =
        "/static/notices.html";

}