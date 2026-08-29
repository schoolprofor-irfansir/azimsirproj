document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

});


/*
==================================================
LOAD DASHBOARD
==================================================
*/

async function loadDashboard() {

    const token =
        localStorage.getItem("access_token");


    if (!token) {

        window.location.href = "/";

        return;

    }


    try {

        const response =
            await fetch(
                "/parent/dashboard",
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        if (!response.ok) {

            localStorage.removeItem(
                "access_token"
            );

            window.location.href = "/";

            return;

        }


        const data =
            await response.json();


        console.log(
            "PARENT DASHBOARD:",
            data
        );


        /*
        ------------------------------
        PARENT
        ------------------------------
        */

        document.getElementById(
            "parentName"
        ).textContent =
            data.parent_name || "Parent";


        /*
        ------------------------------
        CHILD
        ------------------------------
        */

        if (data.child) {

            document.getElementById(
                "studentName"
            ).textContent =
                data.child.name || "Student";


            document.getElementById(
                "studentClass"
            ).textContent =
                data.child.class_name || "";

        }


        /*
        ------------------------------
        ATTENTION
        ------------------------------
        */

        renderAttention(
            data.attention || []
        );


        /*
        ------------------------------
        SCHOOL
        ------------------------------
        */

        renderClasses(
            data.classes || []
        );

    }

    catch (error) {

        console.error(
            "Failed to load dashboard:",
            error
        );

    }

}


/*
==================================================
ATTENTION
==================================================
*/

function renderAttention(items) {

    const container =
        document.getElementById(
            "attentionContainer"
        );


    const count =
        document.getElementById(
            "attentionCount"
        );


    count.textContent =
        items.length;


    container.innerHTML = "";


    if (items.length === 0) {

        container.innerHTML = `

            <div class="empty-state">

                <div class="empty-state-icon">
                    ✓
                </div>

                <h3>
                    You're all caught up
                </h3>

                <p>
                    There is nothing that needs your attention right now.
                </p>

            </div>

        `;

        return;

    }


    /*
    Show newest first
    */

    items
        .sort(
            (a, b) =>
                new Date(b.created_at) -
                new Date(a.created_at)
        )
        .forEach(item => {

            container.innerHTML +=
                createAttentionCard(item);

        });

}


/*
==================================================
CREATE ATTENTION CARD
==================================================
*/

function createAttentionCard(item) {

    const type =
        item.type || "notice";


    let icon = "📢";

    if (type === "permission") {

        icon = "☑";

    }

    else if (type === "assignment") {

        icon = "⚗";

    }

    else if (type === "notice") {

        icon = "📢";

    }


    const urgent =
        item.urgent
            ? "urgent"
            : "";


    const typeLabel =
        type.toUpperCase();


    return `

        <div
            class="attention-card ${urgent}"
            onclick="openAttention(
                '${type}',
                ${item.id}
            )"
        >

            <div class="attention-icon">

                ${icon}

            </div>


            <div class="attention-content">

                <div class="attention-meta">

                    <span
                        class="attention-type ${type}"
                    >
                        ${typeLabel}
                    </span>

                    ${
                        item.due_label
                            ? `
                                <span>
                                    ${item.due_label}
                                </span>
                              `
                            : ""
                    }

                </div>


                <div class="attention-title">

                    ${escapeHtml(
                        item.title
                    )}

                </div>


                <div class="attention-description">

                    ${escapeHtml(
                        item.description || ""
                    )}

                </div>

            </div>


            <div class="attention-arrow">

                ›

            </div>

        </div>

    `;

}


/*
==================================================
OPEN ATTENTION ITEM
==================================================
*/

function openAttention(type, id) {

    if (type === "permission") {

        window.location.href =
            `/static/parent_permissions.html?id=${id}`;

        return;

    }


    if (type === "notice") {

        localStorage.setItem(
            "parent_destination",
            "notices"
        );

        window.location.href =
            "/static/which_child.html";

        return;

    }


    if (type === "assignment") {

        localStorage.setItem(
            "parent_destination",
            "worksheets"
        );

        window.location.href =
            "/static/which_child.html";

        return;

    }

}


/*
==================================================
SCHOOL CLASSES
==================================================
*/

function renderClasses(classes) {

    const container =
        document.getElementById(
            "classesContainer"
        );


    container.innerHTML = "";


    if (classes.length === 0) {

        container.innerHTML = `

            <div class="empty-state">

                <h3>
                    No classes found
                </h3>

                <p>
                    Your child's classes will appear here.
                </p>

            </div>

        `;

        return;

    }


    classes.forEach(classItem => {

        container.innerHTML += `

            <div
                class="class-card"
                onclick="openClass(
                    ${classItem.id}
                )"
            >

                <div>

                    <h3>
                        ${escapeHtml(
                            classItem.class_name
                        )}
                    </h3>

                    <p>
                        ${classItem.subject_count || 0}
                        subjects
                    </p>

                </div>


                <div class="class-arrow">
                    ›
                </div>

            </div>

        `;

    });

}


/*
==================================================
OPEN CLASS
==================================================
*/

function openClass(classId) {

    window.location.href =
        `/static/parent_class.html?class_id=${classId}`;

}


/*
==================================================
PAGE NAVIGATION
==================================================
*/

function switchPage(pageId, button) {

    const pages =
        document.querySelectorAll(".page");


    pages.forEach(page => {

        page.classList.remove("active");

    });


    const selectedPage =
        document.getElementById(pageId);


    if (selectedPage) {

        selectedPage.classList.add(
            "active"
        );

    }


    const navItems =
        document.querySelectorAll(
            ".nav-item"
        );


    navItems.forEach(item => {

        item.classList.remove("active");

    });


    if (button) {

        button.classList.add("active");

    }


    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


/*
==================================================
NOTIFICATIONS
==================================================
*/

function openNotifications() {

    alert(
        "Notifications will be available here."
    );

}


/*
==================================================
LOGOUT
==================================================
*/

function logout() {

    localStorage.removeItem(
        "access_token"
    );

    window.location.href = "/";

}


/*
==================================================
HTML ESCAPE
==================================================
*/

function escapeHtml(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;

}