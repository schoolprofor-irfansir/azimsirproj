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


function subjectCheckboxes(checkedIds = []) {

    if (allSubjects.length === 0) {

        return `<p class="empty-subjects">
            No subjects yet — create the first one below.
        </p>`;

    }

    let html = "";

    allSubjects.forEach(subject => {

        const checked =
            checkedIds.includes(subject.id) ? "checked" : "";

        html += `

            <label class="subject-option">

                <input
                    type="checkbox"
                    class="subjectCheckbox"
                    value="${subject.id}"
                    ${checked}
                >

                ${subject.subject_name}

            </label>

        `;

    });

    return html;

}

function subjectPicker(checkedIds = []) {

    return `

        <div id="subjectOptions">

            ${subjectCheckboxes(checkedIds)}

        </div>

        <div class="new-subject">

            <input
                type="text"
                id="newSubjectName"
                placeholder="New subject name"
            >

            <button type="button" onclick="addSubject()">
                + Create subject
            </button>

        </div>

    `;

}

async function addSubject() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        alert("You are not logged in.");
        window.location.href = "/static/index.html";
        return;
    }

    const input = document.getElementById("newSubjectName");
    const name = input.value.trim();

    if (name === "") {
        alert("Enter a subject name.");
        input.focus();
        return;
    }

    const response = await fetch("/subjects", {

        method: "POST",

        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
        },

        body: JSON.stringify({
            subject_name: name
        })

    });

    if (response.status === 401 || response.status === 403) {

        alert("Your session has expired or you are not authorized.");
        localStorage.removeItem("access_token");
        window.location.href = "/static/index.html";
        return;

    }

    if (response.status === 409) {

        alert(`"${name}" already exists.`);
        return;

    }

    if (!response.ok) {

        alert("Failed to create subject.");
        return;

    }

    const subject = await response.json();

    allSubjects.push(subject);

    allSubjects.sort(
        (a, b) => a.subject_name.localeCompare(b.subject_name)
    );

    // keep whatever the admin already ticked, and tick the new one
    const checkedIds = Array
        .from(document.querySelectorAll(".subjectCheckbox:checked"))
        .map(box => Number(box.value));

    checkedIds.push(subject.id);

    document.getElementById("subjectOptions").innerHTML =
        subjectCheckboxes(checkedIds);

    input.value = "";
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

            ${subjectPicker()}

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

    if (document.getElementById("className")) {

        document.getElementById("className").focus();
        return;

    }

    const content = document.getElementById("content");

    content.insertAdjacentHTML("beforeend", `

        <br>

        <input
            type="text"
            id="className"
            placeholder="Class Name"
        >

        <h3>Assign Subjects</h3>

        ${subjectPicker()}

        <button onclick="addClass()">
            Save
        </button>

    `);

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

    if (response.status === 409) {

        alert(`A class named "${className}" already exists.`);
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