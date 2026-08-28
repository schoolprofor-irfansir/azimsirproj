document.addEventListener("DOMContentLoaded", () => {

    loadClasses();

});


/* =========================
   LOAD TEACHER CLASSES
========================= */

async function loadClasses() {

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
                "/teacher/your_classes",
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
                "classesContainer"
            ).innerHTML = `

                <div class="empty">

                    <h3>
                        Couldn't load classes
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
            "ASSIGN WORKSHEET CLASSES:",
            data
        );


        document.getElementById(
            "teacherName"
        ).innerText =
            `Welcome ${data.teacher_name}`;


        renderClasses(
            data.assignments || []
        );


    } catch (error) {

        console.error(
            "Failed to load classes:",
            error
        );


        document.getElementById(
            "classesContainer"
        ).innerHTML = `

            <div class="empty">

                <h3>
                    Something went wrong
                </h3>

                <p>
                    Couldn't load your classes.
                </p>

            </div>

        `;

    }

}


/* =========================
   RENDER CLASSES
========================= */

function renderClasses(assignments) {

    const container =
        document.getElementById(
            "classesContainer"
        );


    if (assignments.length === 0) {

        container.innerHTML = `

            <div class="empty">

                <h3>
                    No Classes Found
                </h3>

                <p>
                    You currently have no assigned classes.
                </p>

            </div>

        `;

        return;

    }

    container.innerHTML = "";

    assignments.forEach(assignment => {
        container.innerHTML += `
            <div class="class-card">
                <div class="class-info">

                    <h3>
                        ${assignment.class_name}
                    </h3>

                    <p>
                        ${assignment.subject_name}
                    </p>

                </div>

                <button
                    class="select-btn"
                    onclick="
                        openClass(
                            ${assignment.subject_class_id}
                        )
                    "
                >
                    Select
                </button>
            </div>
        `;
    });
}

function openClass(subjectClassId) {

    window.location.href =
        `/static/worksheets.html?subject_class_id=${subjectClassId}&mode=assign`;

}
function goBack() {

    window.location.href =
        "/static/teacher_dashboard.html";

}