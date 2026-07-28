const params = new URLSearchParams(window.location.search);

const subjectClassId = params.get("subject_class_id");

document.addEventListener("DOMContentLoaded", () => {

    loadChapters();

});

async function loadChapters(){

    const response = await fetch(
        `/chapters/${subjectClassId}`
    );

    const chapters = await response.json();

    const container =
        document.getElementById("chapterContainer");

    container.innerHTML = "";

    chapters.forEach(chapter=>{

        container.innerHTML += `

            <div class="chapter-card">

                <h3>${chapter.chapter_name}</h3>

                <p>Status :
                    ${
                        chapter.is_finalized
                        ? "Completed"
                        : "In Progress"
                    }
                </p>

                <button
                    onclick="uploadNotes(${chapter.id})"
                >
                    Upload Notes
                </button>

                <button
                    onclick="finalizeChapter(${chapter.id})"
                >
                    Finalize Chapter
                </button>

            </div>

        `;

    });

}

async function createChapter(){

    const chapterName =
        document.getElementById("chapterName").value;

    if(chapterName===""){

        return;

    }

    await fetch("/chapters",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            chapter_name:chapterName,

            subject_class_id:subjectClassId

        })

    });

    document.getElementById("chapterName").value="";

    loadChapters();

}

function uploadNotes(chapterId){

    window.location.href =
        `/static/upload_notes.html?chapter_id=${chapterId}`;

}

function finalizeChapter(chapterId){

    alert(
        "Finalize API will be added next."
    ); 

}