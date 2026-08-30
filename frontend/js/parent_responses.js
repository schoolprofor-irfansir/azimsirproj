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


    const container =
        document.getElementById(
            "responsesContainer"
        );


    try {

        const response =
            await fetch(
                "/teacher/dashboard/actions",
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

            container.innerHTML = `
                <div class="error-state">
                    <h3>
                        Unable to load responses
                    </h3>

                    <p>
                        Please try again later.
                    </p>
                </div>
            `;

            return;

        }


        const data =
            await response.json();


        console.log(
            "PARENT RESPONSES:",
            data
        );


        renderResponses(data);

    }

    catch (error) {

        console.error(
            "Failed to load parent responses:",
            error
        );


        container.innerHTML = `
            <div class="error-state">

                <h3>
                    Something went wrong
                </h3>

                <p>
                    Unable to load parent responses.
                </p>

            </div>
        `;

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


    const count =
        document.getElementById(
            "responseCount"
        );


    count.textContent =
        responses.length;


    container.innerHTML = "";


    if (responses.length === 0) {

        container.innerHTML = `

            <div class="empty-state">

                <div class="empty-icon">
                    ✓
                </div>

                <h3>
                    No parent responses yet
                </h3>

                <p>
                    Responses to your permission
                    slips will appear here.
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
            new Date(b.created_at) -
            new Date(a.created_at)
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

    let decisionClass = "waiting";
    let decisionLabel = response.response || "Waiting for response";


    if (
        decision === "approved" ||
        decision === "approve"
    ) {

        decisionClass = "approved";
        decisionLabel = "APPROVED";

    }
    else if (
        decision === "disapproved" ||
        decision === "disapprove"
    ) {

        decisionClass = "disapproved";
        decisionLabel = "DISAPPROVED";

    }


    return `

        <div class="response-card">


            <div class="response-header">


                <div class="student-info">

                    <div class="student-avatar">

                        ${getInitial(
                            response.student_name
                        )}

                    </div>


                    <div>

                        <h3>

                            ${escapeHtml(
                                response.student_name
                            )}

                        </h3>

                        <span>
                            Permission Slip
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



            <div class="permission-content">

                <div class="label">
                    Permission Slip
                </div>

                <p>

                    ${escapeHtml(
                        response.content
                    )}

                </p>

            </div>



            <div class="response-footer">

                <span>

                    Responded
                    ${formatDate(
                        response.created_at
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
BACK
==================================================
*/

function goBack() {

    window.history.back();

}