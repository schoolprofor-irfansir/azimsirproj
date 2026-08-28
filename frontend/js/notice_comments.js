document.addEventListener("DOMContentLoaded", () => {

    loadComments();

});


async function loadComments() {

    const token =
        localStorage.getItem("access_token");


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    /*
        Get request ID from URL

        Example:

        notice_comments.html?request_id=5
    */

    const params =
        new URLSearchParams(
            window.location.search
        );


    const requestId =
        params.get("request_id");


    if (!requestId) {

        console.error(
            "No request ID provided."
        );

        const container =
            document.getElementById(
                "commentsContainer"
            );

        if (container) {

            container.innerHTML = `

                <div class="empty">

                    <h3>No Notice Selected</h3>

                    <p>
                        No notice request was provided.
                    </p>

                </div>

            `;

        }

        return;

    }


    console.log(
        "LOADING COMMENTS FOR REQUEST:",
        requestId
    );


    try {

        const response =
            await fetch(
                `/notices/${requestId}/comments`,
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


            const container =
                document.getElementById(
                    "commentsContainer"
                );


            if (container) {

                container.innerHTML = `

                    <div class="empty">

                        <h3>
                            Couldn't load comments
                        </h3>

                    </div>

                `;

            }

            return;

        }


        const comments =
            await response.json();


        console.log(
            "NOTICE COMMENTS:",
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


        const container =
            document.getElementById(
                "commentsContainer"
            );


        if (container) {

            container.innerHTML = `

                <div class="empty">

                    <h3>
                        Something went wrong
                    </h3>

                    <p>
                        Couldn't load parent comments.
                    </p>

                </div>

            `;

        }

    }

}


/* =========================
   RENDER COMMENTS
========================= */

function renderComments(comments) {

    const container =
        document.getElementById(
            "commentsContainer"
        );


    if (!container) {

        console.error(
            "commentsContainer not found in HTML."
        );

        return;

    }


    if (comments.length === 0) {

        container.innerHTML = `

            <div class="empty">

                <h3>
                    No Parent Comments
                </h3>

                <p>
                    No parents have responded
                    to this notice yet.
                </p>

            </div>

        `;

        return;

    }


    container.innerHTML = "";


    comments.forEach(comment => {

        container.innerHTML += `

            <div class="comment-card">

                <div class="comment-top">

                    <h3>
                        ${comment.parent}
                    </h3>

                    <span class="comment-date">

                        ${formatDate(
                            comment.commented_at
                        )}

                    </span>

                </div>


                <div class="comment-meta">

                    Student:
                    ${comment.student}

                </div>


                <div class="comment-content">

                    ${comment.comment_content}

                </div>

            </div>

        `;

    });

}


/* =========================
   DATE FORMAT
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

    window.history.back();

}