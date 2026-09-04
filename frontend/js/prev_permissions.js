document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadPreviousSlips();

    }
);


/*
==================================================
LOAD PREVIOUS PERMISSION SLIPS
==================================================
*/

async function loadPreviousSlips() {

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
            "slipsContainer"
        );


    try {

        const response =
            await fetch(
                "/teacher/permissionslips",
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


            if (
                error.detail ===
                "no slips uploaded until now"
            ) {

                renderEmptyState();

                return;

            }


            console.error(
                "Failed to load permission slips:",
                error
            );


            container.innerHTML = `

                <div class="error-state">

                    <div class="error-icon">
                        !
                    </div>

                    <h3>
                        Unable to load permission slips
                    </h3>

                    <p>
                        Please try again later.
                    </p>

                </div>

            `;

            return;

        }


        const slips =
            await response.json();


        console.log(
            "PREVIOUS PERMISSION SLIPS:",
            slips
        );


        renderSlips(slips);

    }

    catch (error) {

        console.error(
            "Failed to load permission slips:",
            error
        );


        container.innerHTML = `

            <div class="error-state">

                <div class="error-icon">
                    !
                </div>

                <h3>
                    Something went wrong
                </h3>

                <p>
                    Unable to load permission slips.
                </p>

            </div>

        `;

    }

}


/*
==================================================
RENDER SLIPS
==================================================
*/

function renderSlips(slips) {

    const container =
        document.getElementById(
            "slipsContainer"
        );


    container.innerHTML = "";


    if (
        !slips ||
        slips.length === 0
    ) {

        renderEmptyState();

        return;

    }


    /*
    Newest slips first
    */

    slips.sort(
        (a, b) =>
            new Date(b.upload_date) -
            new Date(a.upload_date)
    );


    slips.forEach(
        slip => {

            container.innerHTML +=
                createSlipCard(
                    slip
                );

        }
    );

}


/*
==================================================
CREATE SLIP CARD
==================================================
*/

function createSlipCard(slip) {

    return `

        <div
            class="slip-card"
            onclick="openSlip(${slip.slip_id})"
        >

            <div class="slip-card-header">

                <div class="slip-icon">
                    📄
                </div>


                <div class="slip-info">

                    <span class="slip-label">
                        Permission Slip
                    </span>

                    <span class="slip-date">
                        ${formatDate(
                            slip.upload_date
                        )}
                    </span>

                </div>

            </div>


            <div class="slip-content">

                ${escapeHtml(
                    slip.slip_content
                )}

            </div>


            <div class="slip-card-footer">

                <span>
                    View responses
                </span>

                <span class="arrow">
                    →
                </span>

            </div>

        </div>

    `;

}


/*
==================================================
OPEN SLIP
==================================================
*/

function openSlip(slipId) {

    /*
    We'll connect this to the individual
    slip responses page next.
    */

    console.log(
        "Selected permission slip:",
        slipId
    );

}


/*
==================================================
EMPTY STATE
==================================================
*/

function renderEmptyState() {

    const container =
        document.getElementById(
            "slipsContainer"
        );


    container.innerHTML = `

        <div class="empty-state">

            <div class="empty-icon">
                ✓
            </div>

            <h3>
                No permission slips yet
            </h3>

            <p>
                Permission slips you create
                will appear here.
            </p>

        </div>

    `;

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

function openSlip(slipId) {

    window.location.href =
        `/static/permission_responses.html?slip_id=${slipId}`;

}