const DAY_NAMES = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
];

let items = [];
let windows = [];
let currentWindowScope = "upcoming";
let editingItemId = null;
let menuWindowId = null;
let menuWindow = null;
let editWindowId = null;


// ==========================================
// AUTH HELPERS
// ==========================================

function getToken() {

    return localStorage.getItem("access_token");

}


function requireToken() {

    const token = getToken();

    if (!token) {

        window.location.href = "/";

        return null;

    }

    return token;

}


async function apiFetch(url, options = {}) {

    const token = getToken();

    const headers = {
        ...(options.headers || {})
    };

    if (token) {

        headers.Authorization = `Bearer ${token}`;

    }


    const response = await fetch(
        url,
        {
            ...options,
            headers
        }
    );


    if (response.status === 401 ||
        response.status === 403) {

        window.location.href = "/";

        throw new Error(
            response.status === 401
                ? "Session expired"
                : "Access denied"
        );

    }


    return response;

}


async function errorDetail(response, fallback) {

    try {

        const body = await response.json();

        if (typeof body.detail === "string") {

            return body.detail;

        }

        return fallback;

    } catch (_) {

        return fallback;

    }

}


// ==========================================
// TOAST
// ==========================================

function showToast(message, type = "success") {

    let toast = document.getElementById("canteenToast");

    if (!toast) {

        toast = document.createElement("div");

        toast.id = "canteenToast";

        toast.style.cssText = `
            position: fixed;
            bottom: 24px;
            right: 24px;
            z-index: 200;
            padding: 12px 18px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 600;
            color: white;
            box-shadow: 0 8px 24px rgba(0,0,0,0.18);
            max-width: 340px;
        `;

        document.body.appendChild(toast);

    }


    toast.textContent = message;

    toast.style.background =
        type === "error"
            ? "#b91c1c"
            : "#1d5c3a";

    toast.hidden = false;


    clearTimeout(showToast._timer);

    showToast._timer = setTimeout(
        () => {

            toast.hidden = true;

        },
        3500
    );

}


// ==========================================
// FORMATTING
// ==========================================

function escapeHtml(value) {

    if (value === null || value === undefined) {

        return "";

    }

    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");

}


function formatPrice(value) {

    const number = Number(value);

    if (Number.isNaN(number)) {

        return "₹0";

    }

    return `₹${number % 1 === 0 ? number : number.toFixed(2)}`;

}


function formatDate(isoDate) {

    const [year, month, day] =
        String(isoDate).split("-").map(Number);

    if (!year || !month || !day) {

        return String(isoDate);

    }

    return new Date(year, month - 1, day)
        .toLocaleDateString(
            "en-IN",
            {
                weekday: "short",
                day: "numeric",
                month: "short",
                year: "numeric"
            }
        );

}


function formatTime(value) {

    if (!value) {

        return "";

    }

    const [hours, minutes] =
        String(value).split(":").map(Number);

    if (Number.isNaN(hours) ||
        Number.isNaN(minutes)) {

        return String(value);

    }

    const suffix = hours >= 12 ? "PM" : "AM";

    const hour12 =
        hours % 12 === 0
            ? 12
            : hours % 12;

    return `${hour12}:${String(minutes).padStart(2, "0")} ${suffix}`;

}


function formatDateTime(value) {

    if (!value) {

        return "—";

    }

    const date =
        new Date(value);

    if (Number.isNaN(date.getTime())) {

        return "—";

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
// PANEL SWITCHING
// ==========================================

const PANEL_TITLES = {
    items: "Items",
    schedule: "Weekly Schedule",
    windows: "Canteen Windows",
    wallet: "Wallet"
};


function switchPanel(name) {

    document
        .querySelectorAll(".nav-item[data-panel]")
        .forEach(button => {

            button.classList.toggle(
                "active",
                button.dataset.panel === name
            );

        });


    document
        .querySelectorAll(".panel")
        .forEach(panel => {

            panel.hidden =
                panel.id !== `panel-${name}`;

        });


    const title =
        document.getElementById("topbarTitle");

    if (title) {

        title.textContent =
            PANEL_TITLES[name] || "Canteen";

    }


    if (name === "windows") {

        loadWindows(currentWindowScope);

    }

    if (name === "schedule") {

        loadSchedule();

    }

    if (name === "wallet") {

        loadWallet();

    }

}


// ==========================================
// PAGE LOAD
// ==========================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        const token = requireToken();

        if (!token) {

            return;

        }


        document
            .querySelectorAll(".nav-item[data-panel]")
            .forEach(button => {

                button.addEventListener(
                    "click",
                    () => switchPanel(button.dataset.panel)
                );

            });


        document
            .getElementById("logoutBtn")
            .addEventListener(
                "click",
                () => {

                    localStorage.removeItem(
                        "access_token"
                    );

                    window.location.href = "/";

                }
            );


        // items panel
        document
            .getElementById("itemForm")
            .addEventListener("submit", onItemFormSubmit);

        document
            .getElementById("itemCancelEditBtn")
            .addEventListener("click", exitEditMode);

        // schedule panel
        document
            .getElementById("scheduleForm")
            .addEventListener("submit", onScheduleSave);

        document
            .getElementById("generateWindowsBtn")
            .addEventListener("click", onGenerateWindows);

        // windows panel
        document
            .getElementById("windowForm")
            .addEventListener("submit", onWindowCreate);

        document
            .querySelectorAll(".filter-tab")
            .forEach(tab => {

                tab.addEventListener(
                    "click",
                    () => {

                        currentWindowScope =
                            tab.dataset.scope;

                        document
                            .querySelectorAll(".filter-tab")
                            .forEach(other =>
                                other.classList.toggle(
                                    "active",
                                    other === tab
                                )
                            );

                        loadWindows(currentWindowScope);

                    }
                );

            });

        // modals
        document
            .querySelectorAll("[data-close-modal]")
            .forEach(button => {

                button.addEventListener(
                    "click",
                    closeModals
                );

            });

        document
            .querySelectorAll(".modal-overlay")
            .forEach(overlay => {

                overlay.addEventListener(
                    "click",
                    event => {

                        if (event.target === overlay) {

                            closeModals();

                        }

                    }
                );

            });

        document
            .getElementById("saveMenuBtn")
            .addEventListener("click", onSaveMenu);

        document
            .getElementById("editWindowForm")
            .addEventListener("submit", onEditWindowSave);


        loadItems();

    }
);


function closeModals() {

    document
        .querySelectorAll(".modal-overlay")
        .forEach(overlay => {

            overlay.hidden = true;

        });

}


// ==========================================
// ITEMS
// ==========================================

async function loadItems() {

    try {

        const response =
            await apiFetch("/canteen/items");

        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );

        }

        items = await response.json();

        renderItems();

    } catch (error) {

        console.error(
            "Failed to load items:",
            error
        );

        showToast(
            "Unable to load items.",
            "error"
        );

    }

}


function renderItems() {

    const tbody =
        document.getElementById("itemsTableBody");

    const empty =
        document.getElementById("itemsEmpty");

    const count =
        document.getElementById("itemsCount");


    count.textContent =
        `${items.length} item${items.length === 1 ? "" : "s"}`;


    if (items.length === 0) {

        tbody.innerHTML = "";

        empty.hidden = false;

        return;

    }


    empty.hidden = true;


    tbody.innerHTML =
        items
            .map(item => `
                <tr>
                    <td>
                        <strong>${escapeHtml(item.name)}</strong>
                    </td>
                    <td>${escapeHtml(item.type)}</td>
                    <td>${formatPrice(item.price)}</td>
                    <td>
                        <button
                            type="button"
                            class="toggle-btn ${item.is_available ? "on" : "off"}"
                            data-toggle-item="${item.id}"
                        >
                            ${item.is_available ? "Available" : "Disabled"}
                        </button>
                    </td>
                    <td>
                        <div class="row-actions">
                            <button
                                type="button"
                                class="btn btn-ghost btn-small"
                                data-edit-item="${item.id}"
                            >
                                Edit
                            </button>
                        </div>
                    </td>
                </tr>
            `)
            .join("");


    tbody
        .querySelectorAll("[data-edit-item]")
        .forEach(button => {

            button.addEventListener(
                "click",
                () => enterEditMode(
                    Number(button.dataset.editItem)
                )
            );

        });


    tbody
        .querySelectorAll("[data-toggle-item]")
        .forEach(button => {

            button.addEventListener(
                "click",
                () => toggleItemAvailability(
                    Number(button.dataset.toggleItem)
                )
            );

        });

}


async function onItemFormSubmit(event) {

    event.preventDefault();

    const token = requireToken();

    if (!token) {

        return;

    }


    const name =
        document.getElementById("itemName").value.trim();

    const price =
        Number(document.getElementById("itemPrice").value);

    const type =
        document.getElementById("itemType").value;

    const isAvailable =
        document.getElementById("itemAvailable").checked;

    const message =
        document.getElementById("itemMessage");


    const payload = {
        name,
        price,
        type,
        is_available: isAvailable
    };


    try {

        const response =
            await apiFetch(
                editingItemId
                    ? `/canteen/items/${editingItemId}`
                    : "/canteen/items",
                {
                    method: editingItemId
                        ? "PUT"
                        : "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not save item."
                );

            message.className =
                "form-message error";

            return;

        }


        const wasEditing =
            editingItemId !== null;

        exitEditMode();

        message.textContent =
            wasEditing
                ? "Item updated."
                : "Item added.";

        message.className =
            "form-message success";


        loadItems();

    } catch (error) {

        console.error(
            "Failed to save item:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


function enterEditMode(itemId) {

    const item =
        items.find(entry => entry.id === itemId);

    if (!item) {

        return;

    }


    editingItemId = itemId;


    document.getElementById("itemFormTitle")
        .textContent = "Edit Item";

    document.getElementById("itemSubmitBtn")
        .textContent = "Save Changes";

    document.getElementById("itemCancelEditBtn")
        .hidden = false;

    document.getElementById("itemName")
        .value = item.name;

    document.getElementById("itemPrice")
        .value = item.price;

    document.getElementById("itemType")
        .value = item.type;

    document.getElementById("itemAvailable")
        .checked = item.is_available;

    document.getElementById("itemMessage")
        .textContent = "";

    document.getElementById("itemName")
        .focus();

}


function exitEditMode() {

    editingItemId = null;


    document.getElementById("itemFormTitle")
        .textContent = "Add Item";

    document.getElementById("itemSubmitBtn")
        .textContent = "Add Item";

    document.getElementById("itemCancelEditBtn")
        .hidden = true;

    document.getElementById("itemForm")
        .reset();

    document.getElementById("itemAvailable")
        .checked = true;

    document.getElementById("itemMessage")
        .textContent = "";

}


async function toggleItemAvailability(itemId) {

    const item =
        items.find(entry => entry.id === itemId);

    if (!item) {

        return;

    }


    try {

        const response =
            await apiFetch(
                `/canteen/items/${itemId}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        name: item.name,
                        price: item.price,
                        type: item.type,
                        is_available: !item.is_available
                    })
                }
            );


        if (!response.ok) {

            showToast(
                await errorDetail(
                    response,
                    "Could not update item."
                ),
                "error"
            );

            return;

        }


        loadItems();

    } catch (error) {

        console.error(
            "Failed to toggle item:",
            error
        );

        showToast(
            "Unable to reach the server.",
            "error"
        );

    }

}


// ==========================================
// WEEKLY SCHEDULE
// ==========================================

async function loadSchedule() {

    try {

        const response =
            await apiFetch("/canteen/schedule");

        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );

        }

        const days = await response.json();

        renderScheduleRows(days);

    } catch (error) {

        console.error(
            "Failed to load schedule:",
            error
        );

        showToast(
            "Unable to load schedule.",
            "error"
        );

    }

}


function renderScheduleRows(days) {

    const container =
        document.getElementById("scheduleRows");

    container.innerHTML =
        days
            .map(day => {

                const name =
                    DAY_NAMES[day.day_of_week] ||
                    `Day ${day.day_of_week}`;


                return `
                    <div
                        class="day-row${day.is_enabled ? "" : " disabled"}"
                        data-day-row="${day.day_of_week}"
                    >
                        <input
                            type="checkbox"
                            data-day-enabled="${day.day_of_week}"
                            ${day.is_enabled ? "checked" : ""}
                            aria-label="Enable ${escapeHtml(name)}"
                        >

                        <span class="day-name">
                            ${escapeHtml(name)}
                        </span>

                        <input
                            type="time"
                            data-day-opening="${day.day_of_week}"
                            value="${escapeHtml(day.opening_time)}"
                            ${day.is_enabled ? "" : "disabled"}
                            aria-label="Opens"
                        >

                        <span class="day-sep">to</span>

                        <input
                            type="time"
                            data-day-closing="${day.day_of_week}"
                            value="${escapeHtml(day.closing_time)}"
                            ${day.is_enabled ? "" : "disabled"}
                            aria-label="Closes"
                        >
                    </div>
                `;

            })
            .join("");


    container
        .querySelectorAll("[data-day-enabled]")
        .forEach(checkbox => {

            checkbox.addEventListener(
                "change",
                () => {

                    const row =
                        container.querySelector(
                            `[data-day-row="${checkbox.dataset.dayEnabled}"]`
                        );

                    row.classList.toggle(
                        "disabled",
                        !checkbox.checked
                    );

                    row.querySelectorAll("input[type='time']")
                        .forEach(input => {

                            input.disabled =
                                !checkbox.checked;

                        });

                }
            );

        });

}


function collectSchedulePayload() {

    const days = [];

    for (let day = 0; day < 7; day += 1) {

        const enabled =
            document.querySelector(
                `[data-day-enabled="${day}"]`
            ).checked;

        const opening =
            document.querySelector(
                `[data-day-opening="${day}"]`
            ).value;

        const closing =
            document.querySelector(
                `[data-day-closing="${day}"]`
            ).value;

        days.push({
            day_of_week: day,
            is_enabled: enabled,
            opening_time: opening,
            closing_time: closing
        });

    }

    return days;

}


async function onScheduleSave(event) {

    event.preventDefault();

    const message =
        document.getElementById("scheduleMessage");


    try {

        const response =
            await apiFetch(
                "/canteen/schedule",
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        days: collectSchedulePayload()
                    })
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not save schedule."
                );

            message.className =
                "form-message error";

            return;

        }


        message.textContent =
            "Weekly schedule saved.";

        message.className =
            "form-message success";

    } catch (error) {

        console.error(
            "Failed to save schedule:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


async function onGenerateWindows() {

    const message =
        document.getElementById("scheduleMessage");


    try {

        const response =
            await apiFetch(
                "/canteen/windows/generate",
                {
                    method: "POST"
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not generate windows."
                );

            message.className =
                "form-message error";

            return;

        }


        const body = await response.json();

        message.textContent =
            body.message || "Windows generated.";

        message.className =
            "form-message success";

        showToast(body.message || "Windows generated.");

    } catch (error) {

        console.error(
            "Failed to generate windows:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


// ==========================================
// WINDOWS
// ==========================================

async function loadWindows(scope) {

    try {

        const response =
            await apiFetch(
                `/canteen/windows?scope=${encodeURIComponent(scope)}`
            );

        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );

        }

        windows = await response.json();

        renderWindows();

    } catch (error) {

        console.error(
            "Failed to load windows:",
            error
        );

        showToast(
            "Unable to load windows.",
            "error"
        );

    }

}


function statusBadge(status) {

    const value =
        String(status || "scheduled").toLowerCase();

    return `<span class="status-badge status-${escapeHtml(value)}">${escapeHtml(value)}</span>`;

}


function renderWindows() {

    const tbody =
        document.getElementById("windowsTableBody");

    const empty =
        document.getElementById("windowsEmpty");


    if (windows.length === 0) {

        tbody.innerHTML = "";

        empty.hidden = false;

        return;

    }


    empty.hidden = true;


    tbody.innerHTML =
        windows
            .map(window => {

                const actions = [
                    `<button
                        type="button"
                        class="btn btn-ghost btn-small"
                        data-menu-window="${window.id}"
                    >Menu</button>`
                ];

                if (window.status === "scheduled") {

                    actions.push(
                        `<button
                            type="button"
                            class="btn btn-ghost btn-small"
                            data-edit-window="${window.id}"
                        >Edit</button>`
                    );

                    actions.push(
                        `<button
                            type="button"
                            class="btn btn-success btn-small"
                            data-start-window="${window.id}"
                        >▶ START</button>`
                    );

                }

                if (window.status === "open") {

                    if (window.session_id) {

                        actions.push(
                            `<button
                                type="button"
                                class="btn btn-success btn-small"
                                data-operate-window="${window.id}"
                            >▶ OPERATE</button>`
                        );

                    }

                    actions.push(
                        `<button
                            type="button"
                            class="btn btn-danger btn-small"
                            data-close-window="${window.id}"
                        >■ CLOSE</button>`
                    );

                }

                return `
                    <tr>
                        <td><strong>${formatDate(window.window_date)}</strong></td>
                        <td>${formatTime(window.opening_time)} – ${formatTime(window.closing_time)}</td>
                        <td>${statusBadge(window.status)}</td>
                        <td>${window.item_count}</td>
                        <td><div class="row-actions">${actions.join("")}</div></td>
                    </tr>
                `;

            })
            .join("");


    tbody
        .querySelectorAll("[data-menu-window]")
        .forEach(button => {
            button.addEventListener("click", () =>
                openMenuModal(Number(button.dataset.menuWindow))
            );
        });

    tbody
        .querySelectorAll("[data-edit-window]")
        .forEach(button => {
            button.addEventListener("click", () =>
                openEditWindowModal(Number(button.dataset.editWindow))
            );
        });

    tbody
        .querySelectorAll("[data-start-window]")
        .forEach(button => {
            button.addEventListener("click", () =>
                startWindow(Number(button.dataset.startWindow))
            );
        });

    tbody
        .querySelectorAll("[data-close-window]")
        .forEach(button => {
            button.addEventListener("click", () =>
                closeWindow(Number(button.dataset.closeWindow))
            );
        });

    tbody
        .querySelectorAll("[data-operate-window]")
        .forEach(button => {
            button.addEventListener("click", () => {

                const windowId =
                    Number(button.dataset.operateWindow);

                const entry =
                    windows.find(window => window.id === windowId);

                if (entry && entry.session_id) {

                    window.location.href =
                        `/static/canteen_operations.html?session_id=${entry.session_id}`;

                }

            });
        });

}


async function onWindowCreate(event) {

    event.preventDefault();

    const message =
        document.getElementById("windowMessage");

    const windowDate =
        document.getElementById("windowDate").value;

    const opening =
        document.getElementById("windowOpening").value;

    const closing =
        document.getElementById("windowClosing").value;


    try {

        const response =
            await apiFetch(
                "/canteen/windows",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        window_date: windowDate,
                        opening_time: opening,
                        closing_time: closing
                    })
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not create window."
                );

            message.className =
                "form-message error";

            return;

        }


        message.textContent =
            "Window created.";

        message.className =
            "form-message success";


        loadWindows(currentWindowScope);

    } catch (error) {

        console.error(
            "Failed to create window:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


// ==========================================
// EDIT WINDOW MODAL
// ==========================================

function openEditWindowModal(windowId) {

    const window =
        windows.find(entry => entry.id === windowId);

    if (!window) {

        return;

    }


    editWindowId = windowId;


    document.getElementById("editWindowDate")
        .value = window.window_date;

    document.getElementById("editWindowOpening")
        .value = window.opening_time;

    document.getElementById("editWindowClosing")
        .value = window.closing_time;

    document.getElementById("editWindowMessage")
        .textContent = "";

    document.getElementById("editWindowModal")
        .hidden = false;

}


async function onEditWindowSave(event) {

    event.preventDefault();

    if (editWindowId === null) {

        return;

    }


    const message =
        document.getElementById("editWindowMessage");


    try {

        const response =
            await apiFetch(
                `/canteen/windows/${editWindowId}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        window_date:
                            document.getElementById("editWindowDate").value,
                        opening_time:
                            document.getElementById("editWindowOpening").value,
                        closing_time:
                            document.getElementById("editWindowClosing").value
                    })
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not update window."
                );

            message.className =
                "form-message error";

            return;

        }


        closeModals();

        editWindowId = null;

        showToast("Window updated.");

        loadWindows(currentWindowScope);

    } catch (error) {

        console.error(
            "Failed to update window:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


// ==========================================
// MENU MODAL
// ==========================================

async function openMenuModal(windowId) {

    menuWindowId = windowId;


    try {

        const [windowResponse, itemsResponse] =
            await Promise.all([
                apiFetch(`/canteen/windows/${windowId}`),
                apiFetch("/canteen/items")
            ]);


        if (!windowResponse.ok || !itemsResponse.ok) {

            showToast(
                "Unable to load window menu.",
                "error"
            );

            return;

        }


        menuWindow =
            await windowResponse.json();

        items =
            await itemsResponse.json();


        const selected = {};

        for (const entry of menuWindow.menu_items || []) {

            selected[entry.item_id] =
                entry.selling_price;

        }


        document.getElementById("menuModalTitle")
            .textContent =
                `Menu — ${formatDate(menuWindow.window_date)}`;

        document.getElementById("menuModalSub")
            .textContent =
                `${formatTime(menuWindow.opening_time)} – ${formatTime(menuWindow.closing_time)} · ${menuWindow.status}`;

        document.getElementById("menuMessage")
            .textContent = "";


        const container =
            document.getElementById("menuModalItems");


        if (items.length === 0) {

            container.innerHTML = `
                <p class="empty-note">
                    No items yet. Add items in the Items panel first.
                </p>
            `;

        } else {

            container.innerHTML =
                items
                    .map(item => {

                        const isSelected =
                            Object.prototype.hasOwnProperty.call(
                                selected,
                                item.id
                            );

                        const price =
                            isSelected
                                ? selected[item.id]
                                : item.price;

                        return `
                            <div
                                class="menu-item-row${isSelected ? " selected" : ""}"
                                data-menu-item-row="${item.id}"
                            >
                                <input
                                    type="checkbox"
                                    data-menu-check="${item.id}"
                                    ${isSelected ? "checked" : ""}
                                    ${menuWindow.status !== "scheduled" ? "disabled" : ""}
                                    aria-label="Select ${escapeHtml(item.name)}"
                                >

                                <div>
                                    <div class="menu-item-name">
                                        ${escapeHtml(item.name)}
                                    </div>
                                    <div class="menu-item-meta">
                                        ${escapeHtml(item.type)} · default ${formatPrice(item.price)}
                                    </div>
                                </div>

                                ${item.is_available ? "" : `<span class="menu-item-tag">Unavailable</span>`}

                                <input
                                    type="number"
                                    class="menu-item-price"
                                    min="0"
                                    step="0.01"
                                    data-menu-price="${item.id}"
                                    value="${price}"
                                    ${isSelected && menuWindow.status === "scheduled" ? "" : "disabled"}
                                    aria-label="Window price for ${escapeHtml(item.name)}"
                                >
                            </div>
                        `;

                    })
                    .join("");


            container
                .querySelectorAll("[data-menu-check]")
                .forEach(checkbox => {

                    checkbox.addEventListener(
                        "change",
                        () => {

                            const row =
                                container.querySelector(
                                    `[data-menu-item-row="${checkbox.dataset.menuCheck}"]`
                                );

                            row.classList.toggle(
                                "selected",
                                checkbox.checked
                            );

                            const priceInput =
                                row.querySelector(".menu-item-price");

                            priceInput.disabled =
                                !checkbox.checked ||
                                menuWindow.status !== "scheduled";

                        }
                    );

                });

        }


        document.getElementById("menuModal")
            .hidden = false;

    } catch (error) {

        console.error(
            "Failed to open menu:",
            error
        );

        showToast(
            "Unable to reach the server.",
            "error"
        );

    }

}


async function onSaveMenu() {

    if (menuWindowId === null) {

        return;

    }


    const message =
        document.getElementById("menuMessage");

    const container =
        document.getElementById("menuModalItems");


    const selected = [];

    container
        .querySelectorAll("[data-menu-check]:checked")
        .forEach(checkbox => {

            const itemId =
                Number(checkbox.dataset.menuCheck);

            const priceInput =
                container.querySelector(
                    `[data-menu-price="${itemId}"]`
                );

            const sellingPrice =
                Number(priceInput.value);

            selected.push({
                item_id: itemId,
                selling_price: Number.isNaN(sellingPrice)
                    ? 0
                    : sellingPrice
            });

        });


    try {

        const response =
            await apiFetch(
                `/canteen/windows/${menuWindowId}/menu`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        items: selected
                    })
                }
            );


        if (!response.ok) {

            message.textContent =
                await errorDetail(
                    response,
                    "Could not save menu."
                );

            message.className =
                "form-message error";

            return;

        }


        closeModals();

        showToast("Window menu saved.");

        loadWindows(currentWindowScope);

    } catch (error) {

        console.error(
            "Failed to save menu:",
            error
        );

        message.textContent =
            "Unable to reach the server.";

        message.className =
            "form-message error";

    }

}


// ==========================================
// CLOSE WINDOW
// ==========================================

async function closeWindow(windowId) {

    const confirmed = window.confirm(
        "Close this window? It will end the canteen session and students will no longer be able to purchase from it. This cannot be undone."
    );

    if (!confirmed) {

        return;

    }


    try {

        const response =
            await apiFetch(
                `/canteen/windows/${windowId}/close`,
                {
                    method: "POST"
                }
            );


        if (!response.ok) {

            showToast(
                await errorDetail(
                    response,
                    "Could not close window."
                ),
                "error"
            );

            return;

        }


        const body =
            await response.json();

        showToast(
            `Window closed (session #${body.session_id ?? "—"} ended).`
        );

        loadWindows(currentWindowScope);

    } catch (error) {

        console.error(
            "Failed to close window:",
            error
        );

        showToast(
            "Unable to reach the server.",
            "error"
        );

    }

}


// ==========================================
// START WINDOW
// ==========================================

async function startWindow(windowId) {

    try {

        const response =
            await apiFetch(
                `/canteen/windows/${windowId}/start`,
                {
                    method: "POST"
                }
            );


        if (!response.ok) {

            showToast(
                await errorDetail(
                    response,
                    "Could not start window."
                ),
                "error"
            );

            return;

        }


        const body =
            await response.json();

        showToast(
            `Window started (session #${body.session_id}).`
        );

        window.location.href =
            `/static/canteen_operations.html?session_id=${body.session_id}`;

    } catch (error) {

        console.error(
            "Failed to start window:",
            error
        );

        showToast(
            "Unable to reach the server.",
            "error"
        );

    }

}


// ==========================================
// WALLET
// ==========================================

async function loadWallet() {

    try {

        const [summaryResponse, historyResponse] =
            await Promise.all([
                apiFetch("/canteen/wallet/summary"),
                apiFetch("/canteen/wallet/transactions")
            ]);

        if (!summaryResponse.ok || !historyResponse.ok) {

            throw new Error("HTTP error");

        }

        const summary =
            await summaryResponse.json();

        const transactions =
            await historyResponse.json();


        document.getElementById(
            "walletIncomingBalance"
        ).textContent =
            String(summary.incoming_balance ?? 0);

        document.getElementById(
            "walletCompletedCount"
        ).textContent =
            `${summary.completed_transactions ?? 0} completed transaction(s)`;


        renderWalletTransactions(transactions);

    } catch (error) {

        console.error(
            "Failed to load wallet:",
            error
        );

        showToast(
            "Unable to load wallet.",
            "error"
        );

    }

}


function renderWalletTransactions(transactions) {

    const tbody =
        document.getElementById(
            "walletTableBody"
        );

    const empty =
        document.getElementById(
            "walletEmpty"
        );


    if (transactions.length === 0) {

        tbody.innerHTML = "";

        empty.hidden = false;

        return;

    }


    empty.hidden = true;


    tbody.innerHTML =
        transactions
            .map(transaction => `
                <tr>
                    <td class="payment-id-cell">
                        ${escapeHtml(transaction.payment_id)}
                    </td>
                    <td>${escapeHtml(transaction.parent_name)}</td>
                    <td>${escapeHtml(transaction.student_name)}</td>
                    <td>${escapeHtml(transaction.amount)}</td>
                    <td>${escapeHtml(transaction.tokens)}</td>
                    <td>${statusBadge(transaction.status)}</td>
                    <td>${formatDateTime(transaction.created_at)}</td>
                    <td>${formatDateTime(transaction.completed_at || transaction.cancelled_at)}</td>
                </tr>
            `)
            .join("");

}
