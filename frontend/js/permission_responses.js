document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadResponses();

    }
);


/*
==================================================
LOAD RESPONSES
==================================================
*/

async function loadResponses() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/";

        return;

    }


    /*
    Get slip_id from URL
    */

    const params =
        new URLSearchParams(
            window.location.search
        );


    const slipId =
        params.get(
            "slip_id"
        );


    if (!slipId) {

        renderError(
            "No permission slip was selected."
        );

        return;

    }


    const container =
        document.getElementById(
            "responsesContainer"
        );


    try {

        const response =
            await fetch(
                `/teacher/${slipId}/responses`,
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        if (!response.ok) {

            const error =
                await response.json()
                    .catch(
                        () => ({})
                    );


            console.error(
                "Failed to load responses:",
                error
            );


            if (response.status === 404) {

                renderError(
                    "Permission slip not found."
                );

            }

            else {

                renderError(
                    "Unable to load responses. Please try again later."
                );

            }

            return;

        }


        const responses =
            await response.json();


        console.log(
            "PERMISSION SLIP RESPONSES:",
            responses
        );


        renderResponses(
            responses
        );

    }

    catch (error) {

        console.error(
            "Failed to load permission slip responses:",
            error
        );


        renderError(
            "Something went wrong while loading responses."
        );

    }

}


/*
==================================================
RENDER RESPONSES
==================================================
*/

function renderResponses(responses) {

    const container =
        document.getElementById(
            "responsesContainer"
        );


    container.innerHTML = "";


    if (
        !responses ||
        responses.length === 0
    ) {

        container.innerHTML = `

            <div class="empty-state">

                <div class="empty-icon">
                    ✓
                </div>

                <h3>
                    No responses yet
                </h3>

                <p>
                    Parents have not responded
                    to this permission slip yet.
                </p>

            </div>

        `;

        return;

    }


    /*
    Newest response first
    */

    responses.sort(
        (a, b) =>
            new Date(b.responded_at) -
            new Date(a.responded_at)
    );


    responses.forEach(
        response => {

            container.innerHTML +=
                createResponseCard(
                    response
                );

        }
    );

}


/*
==================================================
CREATE RESPONSE CARD
==================================================
*/

function createResponseCard(response) {

    const decision =
        (response.response || "")
            .trim()
            .toLowerCase();


    let decisionClass =
        "waiting";


    let decisionLabel =
        response.response ||
        "Waiting for response";


    if (
        decision === "approved" ||
        decision === "approve"
    ) {

        decisionClass =
            "approved";

        decisionLabel =
            "APPROVED";

    }


    else if (
        decision === "disapproved" ||
        decision === "disapprove"
    ) {

        decisionClass =
            "disapproved";

        decisionLabel =
            "DISAPPROVED";

    }


    return `

        <div class="response-card">


            <div class="response-header">


                <div class="person-info">


                    <div class="person-avatar">

                        ${getInitial(
                            response.parent_name
                        )}

                    </div>


                    <div class="person-details">

                        <h3>

                            ${escapeHtml(
                                response.parent_name
                            )}

                        </h3>

                        <span>
                            Parent
                        </span>

                    </div>


                </div>


                <div
                    class="
                        decision-badge
                        ${decisionClass}
                    "
                >

                    ${escapeHtml(
                        decisionLabel
                    )}

                </div>


            </div>



            <div class="student-row">

                <span class="label">
                    Student
                </span>

                <span class="student-name">

                    ${escapeHtml(
                        response.student_name
                    )}

                </span>

            </div>



            <div class="response-footer">

                <span>

                    Responded
                    ${formatDate(
                        response.responded_at
                    )}

                </span>

            </div>


        </div>

    `;

}


/*
==================================================
INITIAL
==================================================
*/

function getInitial(name) {

    if (!name) {

        return "?";

    }


    return name
        .trim()
        .charAt(0)
        .toUpperCase();

}


/*
==================================================
DATE
==================================================
*/

function formatDate(value) {

    if (!value) {

        return "—";

    }


    const date =
        new Date(value);


    if (
        Number.isNaN(
            date.getTime()
        )
    ) {

        return value;

    }


    return date.toLocaleString(
        undefined,
        {
            day: "numeric",
            month: "short",
            year: "numeric",
            hour: "numeric",
            minute: "2-digit"
        }
    );

}


/*
==================================================
ESCAPE HTML
==================================================
*/

function escapeHtml(value) {

    const div =
        document.createElement(
            "div"
        );


    div.textContent =
        value ?? "";


    return div.innerHTML;

}


/*
==================================================
ERROR
==================================================
*/

function renderError(message) {

    const container =
        document.getElementById(
            "responsesContainer"
        );


    container.innerHTML = `

        <div class="error-state">

            <div class="error-icon">
                !
            </div>

            <h3>
                Unable to load responses
            </h3>

            <p>
                ${escapeHtml(message)}
            </p>

        </div>

    `;

}


/*
==================================================
BACK
==================================================
*/

function goBack() {

    window.history.back();

}