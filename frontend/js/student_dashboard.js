document.addEventListener("DOMContentLoaded", () => {

    checkLogin();

});

async function checkLogin(){

    const response = await fetch("/me");

    if(response.status !== 200){

        window.location.href = "/static/login.html";

    }

}

function goToNotes(){

    window.location.href =
        "/static/student_notes.html";

}

function goToWorksheets(){

    window.location.href =
        "/static/student_worksheets.html";

}

async function logout(){

    await fetch("/logout",{
        method:"POST"
    });

    window.location.href =
        "/static/login.html";

}