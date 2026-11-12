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

    if (pageId === "walletPage") {

        loadWalletChildren();

    }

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


// =================================
// WALLET / TOP-UP
// =================================

let ticketCountdownTimer = null;
let ticketPollTimer = null;
let activeTicketId = null;
let ticketRemaining = 0;

const TICKET_POLL_MS = 10000;

async function loadWalletChildren() {

    const select =
        document.getElementById("topupChild");

    if (!select) {

        return;

    }


    const token =
        localStorage.getItem("access_token");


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

            throw new Error(
                `HTTP ${response.status}`
            );

        }


        const data =
            await response.json();

        const children =
            data.children || [];


        select.innerHTML =
            children.length
                ? children.map(child => `
                        <option value="${child.student_id}">
                            ${escapeHtml(child.full_name)} · Roll ${escapeHtml(child.roll_no)}
                        </option>
                    `).join("")
                : `<option value="">
                        No children linked
                    </option>`;


        updateTopupHint();

    } catch (error) {

        console.error(
            "Failed to load wallet children:",
            error
        );

        select.innerHTML = `
            <option value="">
                Unable to load children
            </option>
        `;

    }

}


function updateTopupHint() {

    const hint =
        document.getElementById(
            "topupBalanceHint"
        );

    if (hint) {

        hint.textContent =
            "Tokens are credited only after you confirm the payment by scanning the ticket.";

    }

}


function formatTicketCountdown(seconds) {

    const mins =
        Math.floor(seconds / 60);

    const secs =
        String(seconds % 60)
            .padStart(2, "0");

    return `${mins}:${secs}`;

}


function stopTicketTimers() {

    clearInterval(ticketCountdownTimer);
    clearInterval(ticketPollTimer);

    ticketCountdownTimer = null;
    ticketPollTimer = null;

}


function resetTicketStatus() {

    const banner =
        document.getElementById("ticketStatusBanner");

    if (banner) {

        banner.hidden = true;
        banner.className = "ticket-status-banner";

    }

    const qrWrap =
        document.getElementById("ticketQrWrap");

    if (qrWrap) {

        qrWrap.hidden = false;

    }

    const expiryLine =
        document.getElementById("ticketExpiryLine");

    if (expiryLine) {

        expiryLine.hidden = false;

    }

}


function renderTicketCountdown(seconds, paymentId) {

    clearInterval(ticketCountdownTimer);
    ticketCountdownTimer = null;

    ticketRemaining =
        Math.max(0, Math.floor(Number(seconds) || 0));

    const countdown =
        document.getElementById("ticketCountdown");

    countdown.textContent =
        formatTicketCountdown(ticketRemaining);

    if (ticketRemaining <= 0) {

        finalizeExpiredTicket(paymentId);

        return;

    }

    ticketCountdownTimer =
        setInterval(() => {

            ticketRemaining -= 1;

            if (ticketRemaining <= 0) {

                clearInterval(ticketCountdownTimer);
                ticketCountdownTimer = null;

                countdown.textContent = "Expired";

                finalizeExpiredTicket(paymentId);

                return;

            }

            countdown.textContent =
                formatTicketCountdown(ticketRemaining);

        }, 1000);

}


function showTicketOutcome(payment) {

    stopTicketTimers();

    const banner =
        document.getElementById("ticketStatusBanner");

    const title =
        document.getElementById("ticketStatusTitle");

    const text =
        document.getElementById("ticketStatusText");

    document.getElementById("ticketQrWrap").hidden = true;
    document.getElementById("ticketExpiryLine").hidden = true;

    banner.hidden = false;
    banner.className = "ticket-status-banner";

    if (payment.status === "COMPLETED") {

        banner.classList.add("success");
        title.textContent = "Payment complete";
        text.textContent =
            `${payment.tokens} tokens were credited to ${payment.student_name}.`;

    } else if (payment.status === "CANCELLED") {

        banner.classList.add("cancelled");
        title.textContent = "Payment cancelled";
        text.textContent = "No tokens were credited.";

    } else {

        banner.classList.add("expired");
        title.textContent = "Ticket expired";
        text.textContent =
            "No confirmation was received in time, so no tokens were credited.";

    }

}


function applyTicketState(payment, paymentId) {

    if (paymentId !== activeTicketId) {

        return;

    }

    if (payment.status === "PROCESSING") {

        // keep the client countdown aligned with the server clock
        renderTicketCountdown(payment.seconds_remaining, paymentId);

        return;

    }

    activeTicketId = null;

    showTicketOutcome(payment);

}


async function fetchTicketState(paymentId) {

    const token =
        localStorage.getItem("access_token");

    try {

        const response =
            await fetch(
                `/parent/wallet/payments/${encodeURIComponent(paymentId)}`,
                {
                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );

        if (!response.ok) {

            return null;

        }

        return await response.json();

    } catch (error) {

        console.error(
            "Failed to check ticket status:",
            error
        );

        return null;

    }

}


async function pollTicket(paymentId) {

    if (paymentId !== activeTicketId) {

        return;

    }

    const payment =
        await fetchTicketState(paymentId);

    if (payment) {

        applyTicketState(payment, paymentId);

    }

}


async function finalizeExpiredTicket(paymentId) {

    if (!paymentId || paymentId !== activeTicketId) {

        return;

    }

    /*
    Ask the backend now: its lazy-expiry check marks a stale
    PROCESSING ticket FAILED, while a payment confirmed in the
    last seconds is still respected.
    */

    const payment =
        await fetchTicketState(paymentId);

    if (paymentId !== activeTicketId) {

        return;

    }

    if (payment && payment.status !== "PROCESSING") {

        activeTicketId = null;
        showTicketOutcome(payment);

        return;

    }

    if (payment && Number(payment.seconds_remaining) > 0) {

        // server clock disagrees with the local countdown; resync
        renderTicketCountdown(payment.seconds_remaining, paymentId);

        return;

    }

    activeTicketId = null;

    showTicketOutcome({
        status: "FAILED",
        tokens: 0
    });

}


function renderTicket(data) {

    stopTicketTimers();

    activeTicketId = data.payment_id;

    resetTicketStatus();

    document.getElementById(
        "ticketPaymentId"
    ).textContent =
        data.payment_id;

    document.getElementById(
        "ticketStudentName"
    ).textContent =
        data.student_name;

    document.getElementById(
        "ticketAmount"
    ).textContent =
        `${data.amount}`;

    document.getElementById(
        "ticketTokens"
    ).textContent =
        `${data.tokens}`;

    const qrHost =
        document.getElementById("ticketQr");

    qrHost.innerHTML = "";

    if (data.qr_svg) {

        /*
        The QR SVG uses prefixed elements (e.g. <svg:rect>).
        Injected through innerHTML they do not render, so embed
        the SVG as an image instead — standalone XML resolves
        the svg: namespace correctly.
        */

        const qrImage =
            document.createElement("img");

        qrImage.alt = "Payment QR code";

        qrImage.src =
            "data:image/svg+xml;base64," +
            window.btoa(data.qr_svg);

        qrHost.appendChild(qrImage);

    }

    document.getElementById(
        "ticketResult"
    ).hidden = false;


    renderTicketCountdown(
        Number(data.seconds_remaining) || 120,
        data.payment_id
    );


    ticketPollTimer =
        setInterval(
            () => pollTicket(data.payment_id),
            TICKET_POLL_MS
        );

}


document.addEventListener(
    "DOMContentLoaded",
    () => {

        const form =
            document.getElementById(
                "topupForm"
            );

        if (!form) {

            return;

        }


        form.addEventListener(
            "submit",
            async event => {

                event.preventDefault();


                const select =
                    document.getElementById(
                        "topupChild"
                    );

                const amountInput =
                    document.getElementById(
                        "topupAmount"
                    );

                const message =
                    document.getElementById(
                        "topupMessage"
                    );

                const button =
                    document.getElementById(
                        "createTicketBtn"
                    );

                const studentId =
                    Number(select.value);

                const amount =
                    Number(amountInput.value);


                if (!studentId) {

                    message.textContent =
                        "Please select a child.";

                    message.className =
                        "wallet-message error";

                    return;

                }


                if (!Number.isInteger(amount) ||
                    amount < 1) {

                    message.textContent =
                        "Enter a whole token amount (1 or more).";

                    message.className =
                        "wallet-message error";

                    return;

                }


                const token =
                    localStorage.getItem(
                        "access_token"
                    );


                button.disabled = true;


                try {

                    const response =
                        await fetch(
                            "/parent/wallet/payments",
                            {
                                method: "POST",
                                headers: {
                                    "Content-Type":
                                        "application/json",
                                    Authorization:
                                        `Bearer ${token}`
                                },
                                body: JSON.stringify({
                                    student_id:
                                        studentId,
                                    amount,
                                    origin:
                                        window.location.origin
                                })
                            }
                        );


                    if (!response.ok) {

                        let detail =
                            "Could not create the ticket.";

                        try {

                            const error =
                                await response.json();

                            if (typeof error.detail ===
                                "string") {

                                detail =
                                    error.detail;

                            }

                        } catch (_) {
                            // keep default message
                        }

                        message.textContent =
                            detail;

                        message.className =
                            "wallet-message error";

                        return;

                    }


                    const data =
                        await response.json();

                    message.textContent =
                        "Ticket created. Scan the QR with your phone to complete the payment.";

                    message.className =
                        "wallet-message success";

                    renderTicket(data);

                    amountInput.value = "";

                } catch (error) {

                    console.error(
                        "Failed to create ticket:",
                        error
                    );

                    message.textContent =
                        "Unable to reach the server.";

                    message.className =
                        "wallet-message error";

                } finally {

                    button.disabled = false;

                }

            }
        );

    }
);
