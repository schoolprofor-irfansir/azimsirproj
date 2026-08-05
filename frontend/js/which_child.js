document.addEventListener("DOMContentLoaded", () => {

    loadChildren();

});

async function loadChildren(){

    const token =
        localStorage.getItem("access_token");

    const response =
        await fetch("/parent/children",{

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

    const container =
        document.getElementById("childrenContainer");

    container.innerHTML = "";

    data.children.forEach(child=>{

        container.innerHTML += `

            <div class="card">

                <h3>${child.full_name}</h3>

                <p>

                    Roll No:
                    ${child.roll_no}

                </p>

                <button
                    onclick="selectChild(${child.student_id})"
                >
                    Select
                </button>

            </div>

        `;

    });

}

function selectChild(studentId){

    localStorage.setItem(
        "student_id",
        studentId
    );

    window.location.href =
        "/static/subjects.html";

}

function goBack(){

    window.location.href =
        "/static/parent_dashboard.html";

}