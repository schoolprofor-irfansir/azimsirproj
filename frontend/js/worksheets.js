document.addEventListener("DOMContentLoaded", () => {

    loadWorksheets();

});

async function loadWorksheets(){

    const params = new URLSearchParams(window.location.search);

    const subjectClassId =
        params.get("subject_class_id");

    const response =
        await fetch(
            `/subject-class/${subjectClassId}/worksheets`
        );

    const data =
        await response.json();

    const container =
        document.getElementById("worksheetsContainer");

    container.innerHTML = "";

    data.forEach(chapter => {

        container.innerHTML += `

            <div class="card">

                <h3>${chapter.chapter_name}</h3>

                <button
                    class="downloadBtn"
                    onclick="downloadWorksheet(${chapter.chapter_id})"
                >

                    Download Worksheet

                </button>

            </div>

        `;

    });

}

function downloadWorksheet(chapterId){

    window.location.href =
        `/chapter/${chapterId}/worksheet/download`;

}

function goBack(){

    window.location.href =
        "/static/teacher_dashboard.html";

}