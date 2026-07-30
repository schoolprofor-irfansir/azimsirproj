document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

});

async function loadDashboard(){

    const teacherId = localStorage.getItem("teacher_id");

    const response = 
        await fetch(`/teacher/${teacherId}/dashboard`);
        
    const data =
        await response.json();

    document.getElementById("teacherName").innerText =
        `Welcome ${data.teacher_name}`;

    const container =
        document.getElementById("cardsContainer");

    container.innerHTML = "";

    data.assignments.forEach(item=>{

        container.innerHTML += `

            <div class="card">

                <h3>${item.class_name}</h3>

                <p>${item.subject_name}</p>

                <button
                    onclick="openChapters(${item.subject_class_id})"
                >

                    Manage Chapters

                </button>

            </div>

        `;

    });

}

function openChapters(subjectClassId){

    window.location.href =
        `/static/chapters.html?subject_class_id=${subjectClassId}`;

}