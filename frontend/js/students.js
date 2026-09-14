let allSubjects = [];

document.addEventListener("DOMContentLoaded", async () => {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const response = await fetch("/subjects", {
        headers: {
            "Authorization": `Bearer ${token}`
        }
    });

    if (response.status === 401 || response.status === 403) {
        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";
        return;
    }

    if (!response.ok) {
        alert("Failed to load subjects.");
        return;
    }

    allSubjects = await response.json();

    loadClasses();

});


function subjectCheckboxes() {

    let html = "";

    allSubjects.forEach(subject => {

        html += `

            <label>

                <input
                    type="checkbox"
                    class="subjectCheckbox"
                    value="${subject.id}"
                >

                ${subject.subject_name}

            </label>

            <br>

        `;

    });

    return html;

}

async function loadClasses() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const response = await fetch("/classes", {

        headers: {
            "Authorization": `Bearer ${token}`
        }

    });

    if (response.status === 401 || response.status === 403) {
        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";
        return;
    }

    if (!response.ok) {
        alert("Failed to load classes.");
        return;
    }

    const classes = await response.json();

    const content = document.getElementById("content");

    if (classes.length === 0) {

        content.innerHTML = `
            <h2>No Classes Found</h2>

            <p>Create your first class.</p>

            <input
                type="text"
                id="className"
                placeholder="Example: Grade 8 A"
            >

            <h3>Assign Subjects</h3>

            ${subjectCheckboxes()}

            <button onclick="addClass()">
                Add Class
            </button>
        `;

        return;

    }

    let html = `
        <h2>Classes</h2>

        <button onclick="showAddClassForm()">
            + Add Class
        </button>

        <br><br>

        <div id="classList">
    `;

    classes.forEach(cls => {

        html += `
            <div
                class="class-card"
                onclick="openClass(${cls.id})"
            >
                ${cls.class_name}
            </div>
        `;

    });


    html += "</div>";

    content.innerHTML = html;

}

function showAddClassForm() {

    const content = document.getElementById("content");

    content.innerHTML += `

        <br>

        <input
            type="text"
            id="className"
            placeholder="Class Name"
        >

        <h3>Assign Subjects</h3>

        ${subjectCheckboxes()}

        <button onclick="addClass()">
            Save
        </button>

    `;

}

async function addClass() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const className =
        document.getElementById("className").value;

    if (className.trim() === "") {

        alert("Enter class name");
        return;

    }

    const subjects = [];

    document
        .querySelectorAll(".subjectCheckbox:checked")
        .forEach(box => {

            subjects.push(Number(box.value));

        });

    const response = await fetch("/classes", {

        method: "POST",

        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
        },

        body: JSON.stringify({

            class_name: className,
            subjects: subjects

        })

    });

    if (response.status === 401 || response.status === 403) {

        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";
        return;

    }

    if (response.ok) {
        loadClasses();
    }
    else {

        alert("Failed to create class");

    }
}

function openClass(id) {

    window.location.href =
        `/static/show_students.html?class_id=${id}`;

}