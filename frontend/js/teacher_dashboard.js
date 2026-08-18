document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});

async function loadDashboard() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "/static/index.html";
        return;
    }

    const response = await fetch("/teacher/dashboard", {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (!response.ok) {
        console.log(await response.text());
        return;
    }

    const data = await response.json();

    document.getElementById("teacherName").innerText =
        `Welcome ${data.teacher_name}`;

    const container =
        document.getElementById("cardsContainer");

    container.innerHTML = "";
    container.innerHTML += `

        <div class="card">

            <h3>Notices</h3>

            <p>View notices and messages from supervisors.</p>

            <div class="button-group">

                <button onclick="openNotices()">
                    Notices
                </button>

            </div>

        </div>

    `;
    data.assignments.forEach(item => {

        container.innerHTML += `

            <div class="card">

                <h3>${item.class_name}</h3>

                <p>${item.subject_name}</p>

                <div class="button-group">

                    <button
                        onclick="openChapters(${item.subject_class_id})">
                        Manage Chapters
                    </button>

                    <button
                        onclick="openWorksheets(${item.subject_class_id})">
                        Worksheets
                    </button>

                    <button
                        onclick="openFlashcards(${item.subject_class_id})">
                        Flashcards
                    </button>

                </div>

            </div>

        `;

    });

}

function openChapters(subjectClassId){

    window.location.href =
        `/static/chapters.html?subject_class_id=${subjectClassId}`;

}

function openWorksheets(subjectClassId){

    window.location.href =
        `/static/worksheets.html?subject_class_id=${subjectClassId}`;

}

function openFlashcards(subjectClassId){

    window.location.href =
        `/static/flashcards.html?subject_class_id=${subjectClassId}`;

}

function openNotices(){

    window.location.href =
        "/static/notices.html";

}