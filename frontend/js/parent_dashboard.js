document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

});

async function loadDashboard(){

    const token =
        localStorage.getItem("access_token");

    const response =
        await fetch("/parent/dashboard",{

            headers:{
                Authorization:`Bearer ${token}`
            }

        });

    if(!response.ok){

        localStorage.removeItem("access_token");

        window.location.href="/";

        return;

    }

    const data =
        await response.json();

    document.getElementById("parentName").innerText =
        `Welcome ${data.parent_name}`;

}

function goToNotices(){

    window.location.href =
        "/static/parent_notices.html";

}

function goToNotes(){

    window.location.href =
        "/static/which_child.html";

}

function goToWorksheets(){

    window.location.href =
        "/static/subject_worksheets.html";

}

function goToFlashcards(){

    window.location.href =
        "/static/subject_flashcards.html";

}

function logout(){

    localStorage.removeItem("access_token");

    window.location.href="/";

}