const params = new URLSearchParams(window.location.search);

const chapterId = params.get("chapter_id");

let role = "";

document.addEventListener("DOMContentLoaded", async () => {

    await loadChapter();

    await loadNotes();

});

async function loadChapter(){

    const token = localStorage.getItem("access_token");

    const response = await fetch(

        `/chapter/${chapterId}`,

        {
            headers:{
                Authorization:`Bearer ${token}`
            }
        }

    );

    const chapter = await response.json();

    role = chapter.role;

    console.log("ROLE:", role);
    console.log(chapter);


    if(!response.ok){

        window.location.href="/";
        return;

    }

    document.getElementById("chapterTitle").innerText =
        chapter.chapter_name;

    document.getElementById("chapterStatus").innerText =
        chapter.is_finalized
        ? "Completed"
        : "In Progress";

    if(role !== "teacher"){

        document.getElementById("notesFile").style.display = "none";

        document.getElementById("uploadBtn").style.display = "none";

        document.getElementById("finalizeBtn").style.display = "none";

    }

    if(chapter.is_finalized){

        const btn =
            document.getElementById("finalizeBtn");

        if(btn){

            btn.disabled = true;

        }

    }

}

async function loadNotes(){

    const token = localStorage.getItem("access_token");

    const response = await fetch(

        `/chapter/${chapterId}/notes`,

        {
            headers:{
                Authorization:`Bearer ${token}`
            }
        }

    );

    const notes = await response.json();

    const container =
        document.getElementById("notesContainer");

    container.innerHTML = "";

    notes.forEach(note => {

        const filepath = note.filepath;

        const extension =
            filepath.split(".").pop().toLowerCase();

        const url =
            `/uploads/${filepath}`;

        let deleteButton = "";

        if(role === "teacher"){

            deleteButton = `

                <button
                    onclick="deleteNote(${note.id})"
                >
                    Delete
                </button>

            `;

        }

        if(["jpg","jpeg","png","gif","webp"].includes(extension)){

            container.innerHTML += `

                <div class="note">

                    <img
                        src="${url}"
                        alt="Note Image"
                        width="250"
                    >

                    <br>

                    ${deleteButton}

                </div>

            `;

        }

        else if(extension==="pdf"){

            container.innerHTML += `

                <div class="note">

                    <a
                        href="${url}"
                        target="_blank"
                    >
                        📄 Open PDF
                    </a>

                    <br>

                    ${deleteButton}

                </div>

            `;

        }

    });

}

async function uploadNotes(){

    const files =
        document.getElementById("notesFile").files;

    if(files.length===0){

        return;

    }

    const formData =
        new FormData();

    for(let file of files){

        formData.append(
            "files",
            file
        );

    }

    const token =
        localStorage.getItem("access_token");

    await fetch(

        `/chapter/${chapterId}/upload`,

        {

            method:"POST",

            headers:{
                Authorization:`Bearer ${token}`
            },

            body:formData

        }

    );

    loadNotes();

}

async function finalizeChapter(){

    const token =
        localStorage.getItem("access_token");

    await fetch(

        `/chapter/${chapterId}/finalize`,

        {

            method:"PUT",

            headers:{
                Authorization:`Bearer ${token}`
            }

        }

    );

    loadChapter();

}

async function deleteNote(noteId){

    const token =
        localStorage.getItem("access_token");

    const response = await fetch(

        `/notes/${noteId}`,

        {

            method:"DELETE",

            headers:{
                Authorization:`Bearer ${token}`
            }

        }

    );

    if(response.ok){

        loadNotes();

    }
    else{

        alert("Failed to delete note.");

    }

}