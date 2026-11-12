const studentNames = {};

document.addEventListener("DOMContentLoaded", () => {

    const params = new URLSearchParams(window.location.search);

    const classId = params.get("class_id");

    loadStudents(classId);

});

async function loadStudents(classId){

    const token = localStorage.getItem("access_token");

    const response =
        await fetch(
            `/classes/${classId}/students`,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

    if(response.status === 401 || response.status === 403){
        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";
        return;
    }

    if(!response.ok){
        alert("Failed to load students.");
        return;
    }

    const students =
        await response.json();

    const content =
        document.getElementById("studentContent");

    if(students.length === 0){

        content.innerHTML = `

            <h2>Student Details</h2>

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
                placeholder="Student Username"
            >

            <input
                id="password"
                type="password"
                placeholder="Student Password"
            >

            <hr>

            <h2>Parent Details</h2>

            <input
                id="parent_name"
                placeholder="Parent Name"
            >

            <input
                id="parent_username"
                placeholder="Parent Username"
            >

            <input
                id="parent_password"
                type="password"
                placeholder="Parent Password"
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

        studentNames[student.id] = student.full_name;

        html += `

            <tr>

                <td>${student.roll_no}</td>

                <td>${student.full_name}</td>

                <td>

                    <button
                        onclick="showStudentQr(${student.id})"
                    >
                        QR
                    </button>

                    <button
                        onclick="editStudent(${student.id}, ${classId})"
                    >
                        Edit
                    </button>

                    <button
                        onclick="deleteStudent(${student.id}, ${classId})"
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

function showStudentForm(classId){

    const content =
        document.getElementById("studentContent");

    content.innerHTML += `

        <hr>

        <h2>Student Details</h2>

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
            placeholder="Student Username"
        >

        <input
            id="password"
            type="password"
            placeholder="Student Password"
        >

        <hr>

        <h2>Parent Details</h2>

        <input
            id="parent_name"
            placeholder="Parent Name"
        >

        <input
            id="parent_username"
            placeholder="Parent Username"
        >

        <input
            id="parent_password"
            type="password"
            placeholder="Parent Password"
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

    const token = localStorage.getItem("access_token");

    const full_name =
        document.getElementById("full_name").value;

    const roll_no =
        document.getElementById("roll_no").value;

    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;

    const parent_name =
        document.getElementById("parent_name").value;

    const parent_username =
        document.getElementById("parent_username").value;

    const parent_password =
        document.getElementById("parent_password").value;

    const response =
        await fetch(`/classes/${classId}/students`,{

            method:"POST",

            headers:{
                "Content-Type":"application/json",
                "Authorization": `Bearer ${token}`
            },

            body:JSON.stringify({

                full_name:full_name,

                roll_no:roll_no,

                username:username,

                password:password,

                parent_name:parent_name,

                parent_username:parent_username,

                parent_password:parent_password

            })
        });

    if(response.ok){

        const data = await response.json();

        if(!data.student_id){

            alert(data.message || "Student already exists.");

            return;

        }

        await loadStudents(classId);

        showStudentQr(data.student_id, full_name);

    }
    else if(response.status === 401 || response.status === 403){

        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";

    }
    else{
        alert("Failed to add student.");
    }
}

async function deleteStudent(studentId, classId){

    const token = localStorage.getItem("access_token");

    const confirmDelete = confirm(
        "Are you sure you want to delete this student?"
    );

    if(!confirmDelete){
        return;
    }
    const response = await fetch(`/students/${studentId}`,{
        method:"DELETE",
        headers:{
            Authorization: `Bearer ${token}`
        }
    });

    if(response.ok){
        loadStudents(classId);
    }
    else{
        alert("Failed to delete student.");
    }

}

async function editStudent(studentId, classId){

    const token = localStorage.getItem("access_token");

    const full_name =
        prompt("Enter new name:");

    const roll_no =
        prompt("Enter new roll number:");

    const username =
        prompt("Enter new username:");

    if(
        full_name === null ||
        roll_no === null ||
        username === null
    ){
        return;
    }

    const response = await fetch(`/students/${studentId}`,{

        method:"PUT",

        headers:{
            "Content-Type":"application/json",
            "Authorization": `Bearer ${token}`
        },

        body:JSON.stringify({

            full_name:full_name,

            roll_no:Number(roll_no),

            username:username

        })
    });

    if(response.ok){
        loadStudents(classId);
    }
    else{
        alert("Failed to update student.");
    }
}

// =================================
// PERMANENT STUDENT QR IDENTITY
// =================================

let qrObjectUrl = null;

async function showStudentQr(studentId) {

    const token = localStorage.getItem("access_token");

    try {

        const response = await fetch(
            `/students/${studentId}/qr`,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

        if (response.status === 401 || response.status === 403) {

            alert("Your session has expired or you are not authorized.");
            localStorage.removeItem("access_token");
            window.location.href = "/static/index.html";
            return;

        }

        if (!response.ok) {

            alert("Could not load the student QR code.");
            return;

        }

        const blob = await response.blob();

        if (qrObjectUrl) {

            URL.revokeObjectURL(qrObjectUrl);

        }

        qrObjectUrl = URL.createObjectURL(blob);

        openQrModal(qrObjectUrl, studentId);

    } catch (error) {

        console.error("Failed to load student QR:", error);

        alert("Could not load the student QR code.");

    }

}


function openQrModal(url, studentId) {

    closeQrModal();

    const overlay = document.createElement("div");
    overlay.id = "qrModal";
    overlay.className = "qr-modal";

    const card = document.createElement("div");
    card.className = "qr-modal-card";

    const title = document.createElement("h2");
    title.textContent = "Student QR Identity";

    const name = document.createElement("p");
    name.className = "qr-modal-student";
    name.textContent =
        studentNames[studentId] || `Student #${studentId}`;

    const image = document.createElement("img");
    image.src = url;
    image.alt = "Student QR code";
    image.className = "qr-modal-image";

    const note = document.createElement("p");
    note.className = "qr-modal-note";
    note.textContent =
        "Permanent student identity — viewing or downloading never changes it.";

    const actions = document.createElement("div");
    actions.className = "qr-modal-actions";

    const download = document.createElement("a");
    download.href = url;
    download.download =
        `brightloop-student-${studentId}-qr.png`;
    download.className = "qr-download";
    download.textContent = "Download PNG";

    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "Close";
    close.addEventListener("click", closeQrModal);

    actions.appendChild(download);
    actions.appendChild(close);

    card.appendChild(title);
    card.appendChild(name);
    card.appendChild(image);
    card.appendChild(note);
    card.appendChild(actions);

    overlay.appendChild(card);

    overlay.addEventListener("click", event => {

        if (event.target === overlay) {

            closeQrModal();

        }

    });

    document.body.appendChild(overlay);

}


function closeQrModal() {

    const existing = document.getElementById("qrModal");

    if (existing) {

        existing.remove();

    }

}
