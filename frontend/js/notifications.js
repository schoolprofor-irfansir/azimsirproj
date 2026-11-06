let notifications = [];
let currentFilter = "all";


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
            "/";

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
        .querySelectorAll(".filter-button")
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


    /*
    Navigate to whatever the notification
    is pointing at (permission slip, notice, ...).
    Only allow same-origin paths.
    */

    const target =
        notification.link;


    if (target && target.startsWith("/")) {

        window.location.href =
            target;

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

    const normalized =
        (type || "").toLowerCase();


    if (normalized.includes("permission")) {
        return "📄";
    }

    if (normalized.includes("notice") ||
        normalized.includes("announcement")) {
        return "📢";
    }

    if (normalized.includes("assignment") ||
        normalized.includes("worksheet")) {
        return "📝";
    }

    if (normalized.includes("attendance")) {
        return "📅";
    }

    if (normalized.includes("message")) {
        return "💬";
    }

    if (normalized.includes("alert")) {
        return "⚠️";
    }

    return "🔔";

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
        "/";

}