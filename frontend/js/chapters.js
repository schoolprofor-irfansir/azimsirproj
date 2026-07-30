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

        <div
            class="chapter-card"
            onclick="openChapter(${chapter.id})"
        >
            <h3>${chapter.chapter_name}</h3>

            <p>
                ${
                    chapter.is_finalized
                    ? "✅ Completed"
                    : "🟡 In Progress"
                }
            </p>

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
function openChapter(chapterId){

    window.location.href =
        `/static/chapter_details.html?chapter_id=${chapterId}`;

}

