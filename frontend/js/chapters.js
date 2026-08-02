const params = new URLSearchParams(window.location.search);

const subjectClassId = params.get("subject_class_id");

document.addEventListener("DOMContentLoaded", () => {

    loadChapters();

});

async function loadChapters(){

    const token = localStorage.getItem("access_token");

    const response = await fetch(
        `/chapters/${subjectClassId}`,
        {
            headers:{
                Authorization:`Bearer ${token}`
            }
        }
    );

    if (!response.ok) {

    console.log("Status:", response.status);

    const text = await response.text();

    console.log(text);

    alert(`Error ${response.status}`);

    return;
}

    const data = await response.json();

    const role = data.role;

    const chapters = data.chapters;

    const canEdit = role === "teacher";

    const container =
        document.getElementById("chapterContainer");

    container.innerHTML = "";

    chapters.forEach(chapter=>{

        container.innerHTML += `

        <div class="chapter-card">

            <h3>${chapter.chapter_name}</h3>

            <p>
                ${
                    chapter.is_finalized
                    ? "✅ Completed"
                    : "🟡 In Progress"
                }
            </p>

            <button
                onclick="openChapter(${chapter.id})"
            >
                View Notes
            </button>

            ${
                canEdit
                ?
                `
                <button
                    onclick="openChapter(${chapter.id})"
                >
                    Manage Chapter
                </button>
                `
                :
                ""
            }

        </div>

        `;

    });

    // Hide chapter creation controls for students
    if(!canEdit){

        document.getElementById("chapterName").style.display = "none";

        document.querySelector("button[onclick='createChapter()']").style.display = "none";

    }

}

async function createChapter(){

    const chapterName =
        document.getElementById("chapterName").value;

    if(chapterName===""){

        return;

    }

    const token = localStorage.getItem("access_token");

    await fetch("/chapters",{

        method:"POST",

        headers:{
            "Content-Type":"application/json",
            Authorization:`Bearer ${token}`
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