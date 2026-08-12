document.addEventListener("DOMContentLoaded", () => {

    loadWorksheets();

});

async function loadWorksheets(){

    const params =
        new URLSearchParams(window.location.search);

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
                    onclick="downloadWorksheet(${chapter.id})"
                >
                    Download Worksheet
                </button>

                <button
                    class="assignBtn"
                    onclick="assignWorksheet(${chapter.id})"
                >
                    Assign Worksheet
                </button>

            </div>

        `;

    });

}


async function assignWorksheet(chapterId){

    const params =
        new URLSearchParams(window.location.search);

    const subjectClassId =
        params.get("subject_class_id");

    const token =
        localStorage.getItem("access_token");

    const response =
        await fetch(
            `/subject-class/${subjectClassId}/worksheets/${chapterId}/assign`,
            {
                method: "POST",

                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

    if(response.ok){

        alert("Worksheet assigned successfully.");

    }
    else{

        const error =
            await response.text();

        console.error(error);

        alert("Failed to assign worksheet.");

    }

}


function downloadWorksheet(chapterId){

    window.location.href =
        `/chapter/${chapterId}/worksheet/download`;

}


function goBack(){

    window.location.href =
        "/static/teacher_dashboard.html";

}