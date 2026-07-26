document.addEventListener("DOMContentLoaded", () => {

    const params = new URLSearchParams(window.location.search);

    const classId = params.get("class_id");

    loadStudents(classId);

});


async function loadStudents(classId){

    const response =
        await fetch(`/classes/${classId}/students`);

    const students =
        await response.json();

    const content =
        document.getElementById("studentContent");


    if(students.length === 0){

        content.innerHTML = `

            <h2>No Students Found</h2>

            <input
                id="full_name"
                placeholder="Full Name"
            >

            <input
                id="roll_no"
                type="number"
                placeholder="Roll Number"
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

            <br><br>

            <button
                onclick="addStudent(${classId})"
            >
                Add Student
            </button>

        `;

        return;

    }


    let html = `

        <button
            onclick="showStudentForm(${classId})"
        >
            + Add Student
        </button>

        <table>

            <tr>

                <th>Roll No</th>

                <th>Name</th>

                <th>Action</th>

            </tr>

    `;


    students.forEach(student => {

    html += `

        <tr>

            <td>${student.roll_no}</td>

            <td>${student.full_name}</td>

            <td>
                <button onclick="editStudent(${student.id}, ${classId})">
                    Edit
                </button>
                <button onclick="deleteStudent(${student.id}, ${classId})">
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



function showStudentForm(classId){

    const content =
        document.getElementById("studentContent");

    content.innerHTML += `

        <hr>

        <input
            id="full_name"
            placeholder="Full Name"
        >

        <input
            id="roll_no"
            type="number"
            placeholder="Roll Number"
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

        <br><br>

        <button
            onclick="addStudent(${classId})"
        >
            Save Student
        </button>

    `;

}



async function addStudent(classId){

    const full_name =
        document.getElementById("full_name").value;

    const roll_no =
        document.getElementById("roll_no").value;

    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;


    const response =
        await fetch(`/classes/${classId}/students`,{

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                full_name:full_name,

                roll_no:roll_no,

                username:username,

                password:password

            })
        });


    if(response.ok){
        loadStudents(classId);
    }

    else{
        alert("Failed to add student.");
    }

}
async function deleteStudent(studentId, classId){

    const confirmDelete = confirm(
        "Are you sure you want to delete this student?"
    );

    if(!confirmDelete){
        return;
    }

    const response = await fetch(`/students/${studentId}`,{
        method:"DELETE"
    });

    if(response.ok){
        loadStudents(classId);
    }

    else{
        alert("Failed to delete student.");
    }

}

async function editStudent(studentId, classId) {

    const full_name = prompt("Enter new name:");

    const roll_no = prompt("Enter new roll number:");

    const username = prompt("Enter new username:");

    if(full_name === null || roll_no === null || username === null){
        return;
    }

    const response = await fetch(`/students/${studentId}`, {

        method: "PUT",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            full_name: full_name,

            roll_no: Number(roll_no),

            username: username

        })

    });

    if(response.ok){

        loadStudents(classId);

    }
    else{

        alert("Failed to update student.");

    }

}