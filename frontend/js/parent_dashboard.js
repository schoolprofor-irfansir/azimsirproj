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

    localStorage.setItem(
        "parent_destination",
        "notices"
    )

    window.location.href =
        "/static/which_child.html";

}

function goToNotes(){

    localStorage.setItem(
        "parent_destination",
        "notes"
    );

    window.location.href =
        "/static/which_child.html";

}

function goToWorksheets(){

    localStorage.setItem(
        "parent_destination",
        "worksheets"
    );

    window.location.href =
        "/static/which_child.html";

}

function goToFlashcards(){

    localStorage.setItem(
        "parent_destination",
        "flashcards"
    );

    window.location.href =
        "/static/which_child.html";

}

function logout(){

    localStorage.removeItem("access_token");

    window.location.href="/";

}