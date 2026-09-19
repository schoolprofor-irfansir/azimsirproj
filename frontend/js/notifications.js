let notifications = [];
let currentFilter = "all";
let seenTimer = null;


// ==========================================
// PAGE LOAD
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    loadNotifications();

});


// ==========================================
// LOAD NOTIFICATIONS
// ==========================================

async function loadNotifications() {

    const token =
        localStorage.getItem("access_token");

    if (!token) {

        window.location.href =
            "/static/login.html";

        return;

    }

    try {

        const response =
            await fetch(
                "/notifications",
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


        notifications =
            await response.json();


        updateSummary();

        updateUnreadBadge();

        renderNotifications();


        /*
        Start the 5 second timer
        after notifications have loaded.
        */

        startSeenTimer();

    }

    catch (error) {

        console.error(
            "Failed to load notifications:",
            error
        );


        const container =
            document.getElementById(
                "notificationsList"
            );


        container.innerHTML = `
            <div class="empty-state">

                <h3>
                    Unable to load notifications
                </h3>

                <p>
                    Please try refreshing the page.
                </p>

            </div>
        `;

    }

}


// ==========================================
// 5 SECOND SEEN TIMER
// ==========================================

function startSeenTimer() {

    /*
    Clear any existing timer
    before creating a new one.
    */

    if (seenTimer) {

        clearTimeout(seenTimer);

    }


    seenTimer =
        setTimeout(
            () => {

                markNotificationsAsSeen();

            },
            5000
        );

}


// ==========================================
// MARK ALL AS SEEN
// ==========================================

async function markNotificationsAsSeen() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        return;

    }


    /*
    Don't make the request if there
    aren't any unread notifications.
    */

    const hasUnread =
        notifications.some(
            notification =>
                notification.is_read === false
        );


    if (!hasUnread) {

        return;

    }


    try {

        const response =
            await fetch(
                "/notifications/read-all",
                {
                    method: "POST",

                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        console.log(
            "Mark-all response:",
            response.status
        );


        if (!response.ok) {

            console.error(
                "Failed to mark notifications as read:",
                response.status
            );

            return;

        }


        /*
        ------------------------------------------
        UPDATE LOCAL STATE
        ------------------------------------------
        */

        notifications.forEach(
            notification => {

                notification.is_read =
                    true;

            }
        );


        updateSummary();

        updateUnreadBadge();

        renderNotifications();


        console.log(
            "Notifications marked as seen."
        );

    }

    catch (error) {

        console.error(
            "Failed to mark notifications as seen:",
            error
        );

    }

}


// ==========================================
// SUMMARY
// ==========================================

function updateSummary() {

    const total =
        notifications.length;


    const unread =
        notifications.filter(
            notification =>
                notification.is_read === false
        ).length;


    const read =
        total - unread;


    const totalElement =
        document.getElementById(
            "totalCount"
        );

    const unreadElement =
        document.getElementById(
            "unreadCount"
        );

    const readElement =
        document.getElementById(
            "readCount"
        );


    if (totalElement) {

        totalElement.textContent =
            total;

    }


    if (unreadElement) {

        unreadElement.textContent =
            unread;

    }


    if (readElement) {

        readElement.textContent =
            read;

    }

}


// ==========================================
// UNREAD BADGE
// ==========================================

function updateUnreadBadge() {

    const unreadCount =
        notifications.filter(
            notification =>
                notification.is_read === false
        ).length;


    const badge =
        document.getElementById(
            "notificationBadge"
        );


    if (!badge) {

        return;

    }


    if (unreadCount > 0) {

        badge.textContent =
            unreadCount;

        badge.style.display =
            "flex";

    }

    else {

        badge.style.display =
            "none";

    }

}


// ==========================================
// FILTER
// ==========================================

function setFilter(filter) {

    currentFilter =
        filter;


    /*
    Update filter buttons
    */

    document
        .querySelectorAll(".filter-btn")
        .forEach(button => {

            button.classList.remove(
                "active"
            );

        });


    const activeButton =
        document.querySelector(
            `[data-filter="${filter}"]`
        );


    if (activeButton) {

        activeButton.classList.add(
            "active"
        );

    }


    renderNotifications();

}


// ==========================================
// GET FILTERED NOTIFICATIONS
// ==========================================

function getFilteredNotifications() {

    if (currentFilter === "unread") {

        return notifications.filter(
            notification =>
                notification.is_read === false
        );

    }


    if (currentFilter === "read") {

        return notifications.filter(
            notification =>
                notification.is_read === true
        );

    }


    return notifications;

}


// ==========================================
// RENDER NOTIFICATIONS
// ==========================================

function renderNotifications() {

    const container =
        document.getElementById(
            "notificationsList"
        );


    if (!container) {

        return;

    }


    const filtered =
        getFilteredNotifications();


    if (filtered.length === 0) {

        container.innerHTML = `
            <div class="empty-state">

                <div class="empty-icon">
                    🔔
                </div>

                <h3>
                    No notifications
                </h3>

                <p>
                    You're all caught up.
                </p>

            </div>
        `;

        return;

    }


    container.innerHTML =
        filtered
            .map(
                notification =>
                    createNotificationCard(
                        notification
                    )
            )
            .join("");

}


// ==========================================
// CREATE NOTIFICATION CARD
// ==========================================

function createNotificationCard(
    notification
) {

    const unreadClass =
        notification.is_read
            ? ""
            : "unread";


    const icon =
        getNotificationIcon(
            notification.type
        );


    const date =
        formatNotificationDate(
            notification.created_at
        );


    return `
        <div
            class="notification-card ${unreadClass}"
            onclick="handleNotificationClick(${notification.id})"
        >

            <div class="notification-icon">

                ${icon}

            </div>


            <div class="notification-content">

                <div class="notification-header">

                    <h3>
                        ${escapeHtml(
                            notification.title
                        )}
                    </h3>

                    ${
                        !notification.is_read
                            ? `
                                <span class="unread-dot"></span>
                              `
                            : ""
                    }

                </div>


                <p>
                    ${escapeHtml(
                        notification.message
                    )}
                </p>


                <span class="notification-date">

                    ${date}

                </span>

            </div>

        </div>
    `;

}


// ==========================================
// NOTIFICATION CLICK
// ==========================================

async function handleNotificationClick(
    notificationId
) {

    const notification =
        notifications.find(
            item =>
                item.id === notificationId
        );


    if (!notification) {

        return;

    }


    if (!notification.is_read) {

        await markNotificationAsRead(
            notificationId
        );

    }

}


// ==========================================
// MARK ONE NOTIFICATION AS READ
// ==========================================

async function markNotificationAsRead(
    notificationId
) {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        return;

    }


    try {

        const response =
            await fetch(
                `/notifications/${notificationId}/read`,
                {
                    method: "POST",

                    headers: {
                        Authorization:
                            `Bearer ${token}`
                    }
                }
            );


        if (!response.ok) {

            console.error(
                "Failed to mark notification as read:",
                response.status
            );

            return;

        }


        /*
        Update local state
        */

        const notification =
            notifications.find(
                item =>
                    item.id === notificationId
            );


        if (notification) {

            notification.is_read =
                true;

        }


        updateSummary();

        updateUnreadBadge();

        renderNotifications();

    }

    catch (error) {

        console.error(
            "Failed to mark notification as read:",
            error
        );

    }

}


// ==========================================
// ICON
// ==========================================

function getNotificationIcon(type) {

    switch (type) {

        case "assignment":
            return "📝";

        case "notice":
            return "📢";

        case "announcement":
            return "📣";

        case "permission":
            return "📄";

        case "attendance":
            return "📅";

        case "message":
            return "💬";

        case "alert":
            return "⚠️";

        default:
            return "🔔";

    }

}


// ==========================================
// DATE FORMAT
// ==========================================

function formatNotificationDate(
    dateString
) {

    if (!dateString) {

        return "";

    }


    const date =
        new Date(dateString);


    if (Number.isNaN(date.getTime())) {

        return "";

    }


    return date.toLocaleString(
        "en-IN",
        {
            day: "numeric",
            month: "short",
            year: "numeric",
            hour: "numeric",
            minute: "2-digit"
        }
    );

}


// ==========================================
// ESCAPE HTML
// ==========================================

function escapeHtml(value) {

    if (value === null ||
        value === undefined) {

        return "";

    }


    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");

}


// ==========================================
// REFRESH
// ==========================================

function refreshNotifications() {

    loadNotifications();

}


// ==========================================
// GO TO DASHBOARD
// ==========================================

function goDashboard() {

    window.location.href =
        "/static/parent_dashboard.html";

}


// ==========================================
// GO BACK
// ==========================================

function goBack() {

    window.history.back();

}


// ==========================================
// LOGOUT
// ==========================================

function logout() {

    localStorage.removeItem(
        "access_token"
    );


    window.location.href =
        "/static/login.html";

}