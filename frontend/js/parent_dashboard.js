document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();
    checkUnreadNotifications();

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

        const parentName =
            data.parent_name || "Parent";

        document.getElementById(
            "parentName"
        ).textContent = parentName;


        const profileName =
            document.getElementById("profileParentName");

        if (profileName) {
            profileName.textContent = parentName;
        }


        /*
        ------------------------------
        CHILDREN
        ------------------------------
        */

        const childrenContainer =
            document.getElementById("childrenContainer");

        if (childrenContainer) {

            childrenContainer.innerHTML = "";

            const children = data.child || [];

            if (children.length === 0) {

                childrenContainer.innerHTML = `
                    <p>No children linked to this account.</p>
                `;

            } else {

                children.forEach(child => {

                    childrenContainer.innerHTML += `
                        <div class="child-info">

                            <div>
                                <strong>${child.name}</strong>
                            </div>

                            <div>
                                ${child.class_name}
                            </div>

                        </div>
                    `;

                });

            }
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

function renderAttention(items) {

    const container =
        document.getElementById("attentionContainer");

    const count =
        document.getElementById("attentionCount");

    count.textContent = items.length;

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

    items
        .sort(
            (a, b) =>
                new Date(b.created_at) -
                new Date(a.created_at)
        )
        .forEach(item => {

            const card =
                createAttentionCard(item);

            container.appendChild(card);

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

    const urgent =
        item.urgent
            ? "urgent"
            : "";

    const card =
        document.createElement("div");

    card.className =
        `attention-card ${urgent}`;


    /*
    ----------------------------------------------
    CLICK HANDLER
    ----------------------------------------------
    */

    card.addEventListener(
        "click",
        () => openAttention(item)
    );


    /*
    ----------------------------------------------
    ICON
    ----------------------------------------------
    */

    const iconDiv =
        document.createElement("div");

    iconDiv.className =
        "attention-icon";

    iconDiv.textContent =
        icon;


    /*
    ----------------------------------------------
    CONTENT
    ----------------------------------------------
    */

    const content =
        document.createElement("div");

    content.className =
        "attention-content";


    const meta =
        document.createElement("div");

    meta.className =
        "attention-meta";


    const typeSpan =
        document.createElement("span");

    typeSpan.className =
        `attention-type ${type}`;

    typeSpan.textContent =
        type.toUpperCase();


    meta.appendChild(typeSpan);


    if (item.due_label) {

        const dueSpan =
            document.createElement("span");

        dueSpan.textContent =
            item.due_label;

        meta.appendChild(dueSpan);

    }


    const title =
        document.createElement("div");

    title.className =
        "attention-title";

    title.textContent =
        item.title || "";


    const description =
        document.createElement("div");

    description.className =
        "attention-description";

    description.textContent =
        item.description || "";


    content.appendChild(meta);
    content.appendChild(title);
    content.appendChild(description);


    /*
    ----------------------------------------------
    ARROW
    ----------------------------------------------
    */

    const arrow =
        document.createElement("div");

    arrow.className =
        "attention-arrow";

    arrow.textContent =
        "›";


    /*
    ----------------------------------------------
    BUILD CARD
    ----------------------------------------------
    */

    card.appendChild(iconDiv);
    card.appendChild(content);
    card.appendChild(arrow);


    return card;
}


/*
==================================================
OPEN ATTENTION ITEM
==================================================
*/

function openAttention(item) {

    if (item.type === "notice") {

        window.location.href =
            `/static/parent_notices.html?student_id=${item.child_id}&notice_id=${item.id}`;

        return;
    }

    if (item.type === "permission") {

        window.location.href =
            `/static/parent_permission.html?student_id=${item.child_id}&slip_id=${item.id}`;

        return;
    }

    if (item.type === "assignment") {

        window.location.href =
            `/static/parent_assignment.html?student_id=${item.child_id}&assignment_id=${item.id}`;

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

function openNotifications() {

    window.location.href = 
        `/static/notifications.html`
}

function logout() {

    localStorage.removeItem(
        "access_token"
    );

    window.location.href = "/";

}

function escapeHtml(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;

}

async function checkUnreadNotifications() {

    const token = localStorage.getItem("access_token");

    if (!token) {
        return;
    }

    try {

        const response = await fetch("/notifications", {
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        if (!response.ok) {
            return;
        }

        const notifications = await response.json();

        const hasUnread = notifications.some(
            notification => notification.is_read === false
        );

        const notificationButton =
            document.querySelector('[onclick="openNotifications()"]');

        if (!notificationButton) {
            return;
        }

        if (hasUnread) {
            notificationButton.classList.add("has-unread");

            // Optional little badge
            let badge = notificationButton.querySelector(".notification-badge");

            if (!badge) {
                badge = document.createElement("span");
                badge.className = "notification-badge";
                badge.textContent = "!";
                notificationButton.appendChild(badge);
            }

        } else {
            notificationButton.classList.remove("has-unread");

            const badge =
                notificationButton.querySelector(".notification-badge");

            if (badge) {
                badge.remove();
            }
        }

    } catch (error) {

        console.error(
            "Failed to check notifications:",
            error
        );

    }
}



// ==========================================
// ANALYTICS
// ==========================================

async function loadAnalyticsChildren() {

    const token =
        localStorage.getItem("access_token");


    if (!token) {

        window.location.href = "/";

        return;

    }


    const container =
        document.getElementById(
            "analyticsChildrenContainer"
        );


    if (!container) {

        console.error(
            "analyticsChildrenContainer not found"
        );

        return;

    }


    try {

        const response =
            await fetch(
                "/parent/children",
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        if (!response.ok) {

            console.error(
                "Failed to load children:",
                response.status
            );

            return;

        }


        const data =
            await response.json();


        container.innerHTML = "";


        if (
            !data.children ||
            data.children.length === 0
        ) {

            container.innerHTML = `

                <div class="empty-state">

                    <h3>
                        No children linked
                    </h3>

                    <p>
                        There are no children linked
                        to this parent account.
                    </p>

                </div>

            `;

            return;

        }


        data.children.forEach(child => {

            const card =
                document.createElement("buttom");
                
            card.type = "button";

            card.className =
                "analytics-child-card";


            card.onclick = () => {

                selectAnalyticsChild(
                    child.student_id
                );

            };


            card.innerHTML = `

                <div class="analytics-child-info">

                    <h3>
                        ${escapeHtml(
                            child.full_name
                        )}
                    </h3>

                    <p>
                        Roll No:
                        ${child.roll_no}
                    </p>

                </div>


                <div class="analytics-child-arrow">
                    →
                </div>

            `;


            container.appendChild(card);

        });

    }

    catch (error) {

        console.error(
            "Failed to load analytics children:",
            error
        );


        container.innerHTML = `

            <div class="empty-state">

                <h3>
                    Unable to load children
                </h3>

                <p>
                    Please try again.
                </p>

            </div>

        `;

    }

}


// ==========================================
// CHILD SELECTED
// ==========================================

function selectAnalyticsChild(studentId) {

    console.log(
        "Analytics child selected:",
        studentId
    );

    /*
    Nothing else happens yet.

    We will decide later where
    the selected child goes.
    */

}
