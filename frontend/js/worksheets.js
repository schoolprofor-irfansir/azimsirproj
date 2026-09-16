document.addEventListener("DOMContentLoaded", () => {

    loadWorksheets();

});


async function loadWorksheets() {

    const params =
        new URLSearchParams(
            window.location.search
        );

    const subjectClassId =
        params.get("subject_class_id");

    const mode =
        params.get("mode");

    if (!subjectClassId) {

        console.error(
            "Subject class ID is missing."
        );

        return;
    }


    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;
    }


    const response =
        await fetch(
            `/subject-class/${subjectClassId}/worksheets`,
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

        return;
    }


    const data =
        await response.json();


    const container =
        document.getElementById(
            "worksheetsContainer"
        );

    container.innerHTML = "";


    if (data.length === 0) {

        container.innerHTML = `

            <div class="empty">

                <h3>
                    No Worksheets
                </h3>

                <p>
                    No worksheets have been generated
                    for this subject yet.
                </p>

            </div>

        `;

        return;
    }


    data.forEach(worksheet => {

        let actionButton = "";


        if (mode === "assign") {

            actionButton = `

                <button
                    class="assignBtn"
                    onclick="
                        assignWorksheet(
                            ${worksheet.id},
                            ${subjectClassId}
                        )
                    "
                >
                    Assign Worksheet
                </button>

            `;

        } else {

            actionButton = `

                <button
                    class="downloadBtn"
                    onclick="
                        downloadWorksheet(
                            ${worksheet.id}
                        )
                    "
                >
                    Download Worksheet
                </button>

            `;
        }


        container.innerHTML += `

            <div class="card">

                <h3>
                    ${worksheet.chapter_name}
                </h3>

                ${actionButton}

            </div>

        `;

    });
}


/* =========================
   DOWNLOAD WORKSHEET
========================= */

async function downloadWorksheet(chapterId) {

    const token =
        localStorage.getItem(
            "access_token"
        );

    if (!token) {
        window.location.href =
            "/static/index.html";
        return;
    }

    try {

        const response =
            await fetch(
                `/chapter/${chapterId}/worksheet/download`,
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

            alert(
                "You are not authorized to download this worksheet."
            );

            return;
        }

        const blob =
            await response.blob();

        const url =
            window.URL.createObjectURL(blob);

        const a =
            document.createElement("a");

        a.href = url;

        a.download =
            `worksheet_${chapterId}.pdf`;

        document.body.appendChild(a);

        a.click();

        a.remove();

        window.URL.revokeObjectURL(url);

    } catch (error) {

        console.error(
            "Download error:",
            error
        );

        alert(
            "Something went wrong while downloading the worksheet."
        );
    }
}


/* =========================
   ASSIGN WORKSHEET
========================= */

async function assignWorksheet(
    worksheetId,
    subjectClassId
) {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;

    }


    const confirmed =
        confirm(
            "Assign this worksheet to all students in this class?"
        );


    if (!confirmed) {

        return;

    }


    try {

        const response =
            await fetch(
                `/subject-class/${subjectClassId}/worksheets/${worksheetId}/assign`,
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
                "Worksheet assigned successfully."
            );

            return;

        }


        const error =
            await response.text();


        console.error(error);


        alert(
            "Failed to assign worksheet."
        );


    } catch (error) {

        console.error(
            "Assignment error:",
            error
        );


        alert(
            "Something went wrong while assigning the worksheet."
        );

    }

}


/* =========================
   BACK
========================= */

function goBack() {

    const params =
        new URLSearchParams(
            window.location.search
        );

    const mode =
        params.get("mode");


    if (mode === "assign") {

        window.location.href =
            "/static/assign_worksheets.html";

        return;
    }


    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.href =
            "/static/index.html";

        return;
    }


    try {

        const payload =
            JSON.parse(
                atob(
                    token.split(".")[1]
                )
            );


        if (payload.role === "student") {

            window.location.href =
                "/static/student_dashboard.html";

            return;
        }


        if (payload.role === "teacher") {

            window.location.href =
                "/static/teacher_dashboard.html";

            return;
        }


        // Anything unexpected
        window.location.href =
            "/static/index.html";

    } catch (error) {

        console.error(
            "Failed to read token:",
            error
        );

        window.location.href =
            "/static/index.html";
    }
}