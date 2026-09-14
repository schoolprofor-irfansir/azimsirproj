let allClasses = [];

document.addEventListener("DOMContentLoaded", async () => {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const classResponse = await fetch("/classes", {
        headers: {
            "Authorization": `Bearer ${token}`
        }
    });

    if (!classResponse.ok) {
        alert("Failed to load classes.");
        return;
    }

    allClasses = await classResponse.json();

    loadTeachers();
});


function assignmentRows() {

    let html = "";

    allClasses.forEach(cls => {

        html += ` 

            <div>

                <strong>${cls.class_name}</strong>

                <select
                    class="subjectSelect"
                    data-class="${cls.id}"
                >

                    <option value="">
                        -- Select Subject --
                    </option>

                    ${cls.subjects.map(subject => `

                        <option value="${subject.id}">
                            ${subject.subject_name}
                        </option>

                    `).join("")}

                </select>

            </div>

            <br>
        `;
    });

    return html;
}


async function loadTeachers() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const response = await fetch("/teachers", {
        headers: {
            "Authorization": `Bearer ${token}`
        }
    });

    if (response.status === 401 || response.status === 403) {
        alert("You are not authorized.");
        return;
    }

    if (!response.ok) {
        alert("Failed to load teachers.");
        return;
    }

    const teachers = await response.json();

    const content =
        document.getElementById("teacherContent");


    if (teachers.length === 0) {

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

            <label>
                <input
                    type="checkbox"
                    id="is_supervisor"
                >
                Supervisor
            </label>

            <h3>Assign Subjects</h3>

            ${assignmentRows()}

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

                <th>Assignments</th>

                <th>Action</th>

            </tr>

    `;


    teachers.forEach(teacher => {

        html += `

            <tr>

                <td>${teacher.full_name}</td>

                <td>${teacher.username}</td>

                <td>

                    ${
                        teacher.assignments
                            .map(a => `${a.class_name} (${a.subject})`)
                            .join("<br>")
                    }

                </td>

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


function showTeacherForm() {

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

        <label>

            <input
                type="checkbox"
                id="is_supervisor"
            >

            Supervisor

        </label>

        <h3>Assign Subjects</h3>

        ${assignmentRows()}

        <button
            onclick="addTeacher()"
        >
            Save Teacher
        </button>

    `;
}


async function addTeacher() {

    const token =
        localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }


    const full_name =
        document.getElementById("full_name").value;

    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;

    const is_supervisor =
        document.getElementById("is_supervisor").checked;

    const role =
        is_supervisor ? "supervisor" : "teacher";


    const assignments = [];

    document
        .querySelectorAll(".subjectSelect")
        .forEach(select => {

            if (select.value !== "") {

                assignments.push({

                    class_id:
                        Number(select.dataset.class),

                    subject_id:
                        Number(select.value)

                });

            }

        });


    const response = await fetch("/teachers", {

        method: "POST",

        headers: {

            "Content-Type": "application/json",

            "Authorization":
                `Bearer ${token}`

        },

        body: JSON.stringify({

            full_name,
            username,
            password,
            role,
            assignments

        })

    });


    if (response.status === 401 ||
        response.status === 403) {

        alert("You are not authorized.");
        return;
    }


    if (response.ok) {

        loadTeachers();

    }
    else {

        const error =
            await response.text();

        console.log(error);

        alert("Couldn't create teacher.");

    }
}


async function editTeacher(id) {

    const full_name =
        prompt("New Name");

    const username =
        prompt("New Username");


    if (full_name == null) {
        return;
    }


    const token =
        localStorage.getItem("access_token");


    const response =
        await fetch(`/teachers/${id}`, {

            method: "PUT",

            headers: {

                "Content-Type": "application/json",

                "Authorization":
                    `Bearer ${token}`

            },

            body: JSON.stringify({

                full_name,

                username

            })

        });


    if (response.status === 401 ||
        response.status === 403) {

        alert("You are not authorized.");
        return;
    }


    if (response.ok) {

        loadTeachers();

    }
}


async function deleteTeacher(id) {

    if (!confirm("Delete teacher?")) {
        return;
    }


    const token =
        localStorage.getItem("access_token");


    const response =
        await fetch(`/teachers/${id}`, {

            method: "DELETE",

            headers: {

                "Authorization":
                    `Bearer ${token}`

            }

        });


    if (response.status === 401 ||
        response.status === 403) {

        alert("You are not authorized.");
        return;
    }


    if (response.ok) {

        loadTeachers();

    }
}


function openClass(id) {

    window.location.href =
        `/static/show_students.html?class_id=${id}`;

}