const params = new URLSearchParams(window.location.search);

const chapterId = params.get("chapter_id");

document.addEventListener("DOMContentLoaded", () => {

    loadChapter();

    loadNotes();

});

async function loadChapter(){

    const response =
        await fetch(`/chapter/${chapterId}`);

    const chapter =
        await response.json();

    document.getElementById("chapterTitle").innerText =
        chapter.chapter_name;

    document.getElementById("chapterStatus").innerText =
        chapter.is_finalized
        ? "Completed"
        : "In Progress";

    if(chapter.is_finalized){

        document
            .getElementById("finalizeBtn")
            .disabled = true;

    }

}

async function loadNotes(){

    const response =
        await fetch(`/chapter/${chapterId}/notes`);

    const notes =
        await response.json();

    console.log(notes);

    const container =
        document.getElementById("notesContainer");

    container.innerHTML = "";

    notes.forEach(note => {

    const filepath = note.filepath;

    const extension = filepath.split(".").pop().toLowerCase();

    const url = `/uploads/${filepath}`;

    if (["jpg", "jpeg", "png", "gif", "webp"].includes(extension)) {

        container.innerHTML += `
            <div class="note">

                <img src="${url}" alt="Note Image" width="250">

                <br>

                <button onclick="deleteNote(${note.id})">
                    Delete
                </button>

            </div>
        `;
    }
    else if (extension === "pdf") {

        container.innerHTML += `
            <div class="note">

                <a href="${url}" target="_blank">
                    📄 Open PDF
                </a>

                <br>

                <button onclick="deleteNote(${note.id})">
                    Delete
                </button>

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

    await fetch(

        `/chapter/${chapterId}/upload`,

        {

            method:"POST",

            body:formData

        }

    );

    loadNotes();

}

async function finalizeChapter(){

    await fetch(

        `/chapter/${chapterId}/finalize`,

        {

            method:"PUT"

        }

    );

    loadChapter();

}

async function deleteNote(noteId){

    const response = await fetch(

        `/notes/${noteId}`,

        {
            method: "DELETE"
        }

    );

    if(response.ok){

        loadNotes();

    }
    else{

        alert("Failed to delete note.");

    }

}