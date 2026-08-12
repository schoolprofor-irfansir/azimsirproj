document.addEventListener("DOMContentLoaded", () => {

    loadSubjects();

});

async function loadSubjects(){

    const token =
        localStorage.getItem("access_token");

    const payload =
        JSON.parse(atob(token.split(".")[1]));

    let endpoint;

    if(payload.role === "student"){

        endpoint = "/student/dashboard";

    }
    else if(payload.role === "parent"){

        const studentId =
            localStorage.getItem("student_id");

        endpoint =
            `/parent/subjects/${studentId}`;

    }

    const response =
        await fetch(endpoint,{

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

    document.getElementById("studentName").innerText =
        `Welcome ${data.student_name}`;

    const container =
        document.getElementById("subjectsContainer");

    container.innerHTML = "";

    data.subjects.forEach(subject=>{

        container.innerHTML += `

            <div class="card">

                <h3>${subject.subject_name}</h3>

                <button
                    onclick="openChapters(${subject.subject_class_id})"
                >
                    View Chapters
                </button>

            </div>

        `;

    });

}

function openChapters(subjectClassId){

    const destination =
        localStorage.getItem("subjects_destination");

    if(destination === "assignments"){

        window.location.href =
            `/static/assignment_chapters.html?subject_class_id=${subjectClassId}`;

    }

    else{

        window.location.href =
            `/static/chapters.html?subject_class_id=${subjectClassId}`;

    }

}

function goBack(){

    const token =
        localStorage.getItem("access_token");

    const payload =
        JSON.parse(atob(token.split(".")[1]));

    if(payload.role === "student"){

        window.location.href =
            "/static/student_dashboard.html";

    }
    else{

        window.location.href =
            "/static/which_child.html";

    }

}