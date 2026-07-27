let allClasses = [];

document.addEventListener("DOMContentLoaded", async () => {

    const classResponse = await fetch("/classes");
    allClasses = await classResponse.json();

    loadTeachers();

});



function classCheckboxes(){

    let html = "";

    allClasses.forEach(cls => {

        html += `

            <label>

                <input
                    type="checkbox"
                    class="classCheckbox"
                    value="${cls.id}"
                >

                ${cls.class_name}

            </label>

            <br>

        `;

    });

    return html;

}



async function loadTeachers(){

    const response =
        await fetch("/teachers");

    const teachers =
        await response.json();

    const content =
        document.getElementById("teacherContent");


    if(teachers.length===0){

        content.innerHTML = `

            <h2>No Teachers Found</h2>

            <input
                id="full_name"
                placeholder="Full Name"
            >

            <input
                id="username"
                placeholder="Username"
            >

            <input
                id="password"
                type="password"
                placeholder="Password"
            >

            <h3>Assign Classes</h3>

            ${classCheckboxes()}

            <button
                onclick="addTeacher()"
            >
                Add Teacher
            </button>

        `;

        return;

    }


    let html = `

        <button
            onclick="showTeacherForm()"
        >
            + Add Teacher
        </button>

        <table>

            <tr>

                <th>Name</th>

                <th>Username</th>

                <th>Classes</th>

                <th>Action</th>

            </tr>

    `;


    teachers.forEach(teacher => {

        html += `

            <tr>

                <td>${teacher.full_name}</td>

                <td>${teacher.username}</td>

                <td>${teacher.classes.join(", ")}</td>

                <td>

                    <button
                        onclick="editTeacher(${teacher.id})"
                    >
                        Edit
                    </button>

                    <button
                        onclick="deleteTeacher(${teacher.id})"
                    >
                        Delete
                    </button>

                </td>

            </tr>

        `;

    });


    html += `

        </table>

    `;

    content.innerHTML = html;

}



function showTeacherForm(){

    const content =
        document.getElementById("teacherContent");

    content.innerHTML += `

        <hr>

        <input
            id="full_name"
            placeholder="Full Name"
        >

        <input
            id="username"
            placeholder="Username"
        >

        <input
            id="password"
            type="password"
            placeholder="Password"
        >

        <h3>Assign Classes</h3>

        ${classCheckboxes()}

        <button
            onclick="addTeacher()"
        >
            Save Teacher
        </button>

    `;

}



async function addTeacher(){

    const full_name =
        document.getElementById("full_name").value;

    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;


    const classes = [];

    document
        .querySelectorAll(".classCheckbox:checked")
        .forEach(box => {

            classes.push(Number(box.value));

        });


    const response =
        await fetch("/teachers",{

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                full_name,

                username,

                password,

                classes

            })

        });


    if(response.ok){

        loadTeachers();

    }
    else{

        alert("Couldn't create teacher.");

    }

}



async function editTeacher(id){

    const full_name =
        prompt("New Name");

    const username =
        prompt("New Username");


    if(full_name==null){
        return;
    }


    const response =
        await fetch(`/teachers/${id}`,{

            method:"PUT",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                full_name,

                username

            })

        });


    if(response.ok){

        loadTeachers();

    }

}



async function deleteTeacher(id){

    if(!confirm("Delete teacher?")){
        return;
    }

    const response =
        await fetch(`/teachers/${id}`,{

            method:"DELETE"

        });


    if(response.ok){

        loadTeachers();

    }

}