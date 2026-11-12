let sessionId = null;

let operations = null;

let cart = new Map();

let checkoutRequestId = null;

let qrFile = null;

let identifiedStudent = null;

let submitting = false;


// =================================
// BOOT
// =================================

document.addEventListener("DOMContentLoaded", init);


async function init() {

    const token =
        localStorage.getItem("access_token");

    if (!token) {

        window.location.href = "/";

        return;

    }


    sessionId =
        Number(
            new URLSearchParams(
                window.location.search
            ).get("session_id")
        );


    if (!sessionId) {

        window.location.href =
            "/static/canteen_management.html";

        return;

    }


    bindEvents();

    await loadOperations();

}


// =================================
// API HELPERS
// =================================

function authHeaders() {

    return {
        Authorization:
            `Bearer ${localStorage.getItem("access_token")}`
    };

}


async function apiFetch(url, options = {}) {

    return fetch(url, {

        ...options,

        headers: {
            ...(options.headers || {}),
            ...authHeaders()
        }

    });

}


async function readError(response, fallback) {

    try {

        const body = await response.json();

        return body.detail || fallback;

    } catch (error) {

        return fallback;

    }

}


// =================================
// OPERATIONS DATA
// =================================

async function loadOperations() {

    try {

        const response = await apiFetch(
            `/canteen/sessions/${sessionId}/operations`
        );


        if (
            response.status === 401
            || response.status === 403
        ) {

            localStorage.removeItem("access_token");

            window.location.href = "/";

            return;

        }


        if (!response.ok) {

            setMessage(
                await readError(
                    response,
                    "Could not load this canteen session."
                ),
                true
            );

            return;

        }


        operations = await response.json();

        render();

    } catch (error) {

        console.error(
            "Failed to load operations:",
            error
        );

        setMessage(
            "Unable to reach the server.",
            true
        );

    }

}


function canSell() {

    return Boolean(
        operations
        && operations.session_status === "open"
        && operations.window_status === "open"
    );

}


function render() {

    renderHeader();

    renderMenu();

    renderCart();

}


function renderHeader() {

    document
        .getElementById("windowDate")
        .textContent =
            formatDate(operations.window_date);


    document
        .getElementById("windowTime")
        .textContent =
            `${formatTime(operations.opening_time)} – ${formatTime(operations.closing_time)}`;


    const status =
        document.getElementById("sessionStatus");

    status.textContent =
        canSell() ? "OPEN" : "CLOSED";

    status.className =
        `ops-status ${canSell() ? "open" : "closed"}`;


    document
        .getElementById("closeWindowBtn")
        .hidden = !canSell();


    if (canSell()) {

        setMessage("", false);

    } else {

        setMessage(
            "This canteen session is closed. Purchases are disabled.",
            false
        );

    }

}


// =================================
// MENU
// =================================

function renderMenu() {

    const grid =
        document.getElementById("menuGrid");

    const empty =
        document.getElementById("menuEmpty");

    const items =
        operations ? operations.items : [];


    if (items.length === 0) {

        grid.innerHTML = "";

        empty.hidden = false;

        return;

    }


    empty.hidden = true;


    grid.innerHTML =
        items
            .map(item => {

                const quantity =
                    cart.get(item.window_item_id) || 0;

                const disabled =
                    !canSell() || !item.is_available;


                return `
                    <article class="menu-card ${disabled ? "is-disabled" : ""}">

                        <div class="menu-top">

                            <span class="type-chip">
                                ${escapeHtml(item.type || "Item")}
                            </span>

                            <span class="price">
                                ${formatPrice(item.selling_price)}
                            </span>

                        </div>

                        <h3>
                            ${escapeHtml(item.item_name)}
                        </h3>

                        <p class="menu-status">
                            ${item.is_available ? "Available" : "Unavailable"}
                        </p>

                        <div class="qty-stepper">

                            <button
                                type="button"
                                data-dec="${item.window_item_id}"
                                aria-label="Decrease quantity"
                                ${quantity === 0 ? "disabled" : ""}
                            >
                                −
                            </button>

                            <span class="qty-value">
                                ${quantity}
                            </span>

                            <button
                                type="button"
                                data-inc="${item.window_item_id}"
                                aria-label="Increase quantity"
                                ${disabled ? "disabled" : ""}
                            >
                                +
                            </button>

                        </div>

                    </article>
                `;

            })
            .join("");

}


function changeQuantity(windowItemId, delta) {

    if (!canSell()) {

        return;

    }


    const item =
        operations.items.find(
            entry => entry.window_item_id === windowItemId
        );


    if (!item || !item.is_available) {

        return;

    }


    const current =
        cart.get(windowItemId) || 0;

    const next =
        Math.min(99, Math.max(0, current + delta));


    if (next === 0) {

        cart.delete(windowItemId);

    } else {

        cart.set(windowItemId, next);

    }


    renderMenu();

    renderCart();

}


// =================================
// CART
// =================================

function cartEntries() {

    if (!operations) {

        return [];

    }


    return operations.items
        .filter(item => (cart.get(item.window_item_id) || 0) > 0)
        .map(item => {

            const quantity =
                cart.get(item.window_item_id);

            return {
                ...item,
                quantity,
                line_total:
                    Number(item.selling_price) * quantity
            };

        });

}


function cartTotal() {

    return cartEntries()
        .reduce(
            (sum, item) => sum + item.line_total,
            0
        );

}


function cartQuantityTotal() {

    return cartEntries()
        .reduce(
            (sum, item) => sum + item.quantity,
            0
        );

}


function renderCart() {

    const lines =
        document.getElementById("cartLines");

    const empty =
        document.getElementById("cartEmpty");

    const entries =
        cartEntries();


    if (entries.length === 0) {

        lines.innerHTML = "";

        empty.hidden = false;

    } else {

        empty.hidden = true;

        lines.innerHTML =
            entries
                .map(entry => `
                    <div class="cart-line">

                        <div class="cart-line-info">

                            <span class="cart-line-name">
                                ${escapeHtml(entry.item_name)}
                            </span>

                            <span class="cart-line-price">
                                ${formatPrice(entry.selling_price)} each
                            </span>

                        </div>

                        <div class="cart-line-controls">

                            <button
                                type="button"
                                data-dec="${entry.window_item_id}"
                                aria-label="Decrease quantity"
                            >
                                −
                            </button>

                            <span class="qty-value">
                                ${entry.quantity}
                            </span>

                            <button
                                type="button"
                                data-inc="${entry.window_item_id}"
                                aria-label="Increase quantity"
                            >
                                +
                            </button>

                            <button
                                type="button"
                                class="remove-btn"
                                data-remove="${entry.window_item_id}"
                                aria-label="Remove item"
                            >
                                ×
                            </button>

                        </div>

                        <span class="cart-line-total">
                            ${formatPrice(entry.line_total)}
                        </span>

                    </div>
                `)
                .join("");

    }


    document
        .getElementById("cartTotal")
        .textContent =
            formatPrice(cartTotal());


    document
        .getElementById("cartItemCount")
        .textContent =
            String(cartQuantityTotal());


    document
        .getElementById("cartCountBadge")
        .textContent =
            `${cartQuantityTotal()} item${cartQuantityTotal() === 1 ? "" : "s"}`;


    document
        .getElementById("checkoutBtn")
        .disabled =
            !canSell() || entries.length === 0;


    document
        .getElementById("clearCartBtn")
        .disabled =
            entries.length === 0;

}


function clearCart() {

    cart.clear();

    renderMenu();

    renderCart();

}


// =================================
// CHECKOUT: OPEN / STEPS
// =================================

function openCheckout() {

    if (!canSell() || cart.size === 0) {

        return;

    }


    checkoutRequestId =
        createRequestId();


    resetCheckoutUi();

    document
        .getElementById("methodTotal")
        .textContent =
            formatPrice(cartTotal());

    showStep("method");

    document
        .getElementById("checkoutOverlay")
        .hidden = false;

    document.body.classList.add("no-scroll");

}


function closeCheckout() {

    if (submitting) {

        return;

    }


    const successStep =
        !document.getElementById("stepSuccess").hidden;

    document
        .getElementById("checkoutOverlay")
        .hidden = true;

    document.body.classList.remove("no-scroll");


    if (successStep) {

        processNextStudent();

    }

}


function resetCheckoutUi() {

    clearCheckoutError();

    qrFile = null;

    identifiedStudent = null;


    const input =
        document.getElementById("qrFileInput");

    input.value = "";


    document
        .getElementById("uploadLabel")
        .textContent =
            "Choose QR image";

    document
        .getElementById("identifyBtn")
        .disabled = true;

    document
        .getElementById("studentCard")
        .hidden = true;

    document
        .getElementById("confirmTokensBtn")
        .disabled = true;

    document
        .getElementById("confirmTokensBtn")
        .textContent =
            "Confirm token payment";

    const cash =
        document.getElementById("confirmCashBtn");

    cash.disabled = false;

    cash.textContent =
        "Cash received — complete purchase";

}


function showStep(name) {

    ["method", "cash", "tokens", "success"]
        .forEach(step => {

            document
                .getElementById(`step${capitalize(step)}`)
                .hidden =
                    step !== name;

        });

}


function capitalize(value) {

    return value.charAt(0).toUpperCase() + value.slice(1);

}


// =================================
// CHECKOUT: CASH
// =================================

function showCashStep() {

    const entries =
        cartEntries();


    document
        .getElementById("cashSummary")
        .innerHTML =
            summaryHtml(entries) +
            `
                <div class="summary-row total">
                    <span>Total received</span>
                    <strong>${formatPrice(cartTotal())}</strong>
                </div>
            `;


    showStep("cash");

}


// =================================
// CHECKOUT: STUDENT TOKENS
// =================================

function showTokensStep() {

    showStep("tokens");

}


function onQrFileChange(event) {

    qrFile =
        event.target.files
            ? event.target.files[0] || null
            : null;


    identifiedStudent = null;

    document
        .getElementById("studentCard")
        .hidden = true;

    document
        .getElementById("confirmTokensBtn")
        .disabled = true;


    document
        .getElementById("uploadLabel")
        .textContent =
            qrFile
                ? qrFile.name
                : "Choose QR image";


    document
        .getElementById("identifyBtn")
        .disabled =
            !qrFile || !canSell();

}


async function identifyStudent() {

    if (!qrFile) {

        showCheckoutError(
            "Choose the student's QR image first."
        );

        return;

    }


    const button =
        document.getElementById("identifyBtn");

    button.disabled = true;

    button.textContent = "Identifying…";

    clearCheckoutError();


    try {

        const form = new FormData();

        form.append(
            "file",
            qrFile,
            qrFile.name || "student-qr.png"
        );


        const response = await apiFetch(
            `/canteen/sessions/${sessionId}/identify`,
            {
                method: "POST",
                body: form
            }
        );


        if (
            response.status === 401
            || response.status === 403
        ) {

            localStorage.removeItem("access_token");

            window.location.href = "/";

            return;

        }


        if (!response.ok) {

            identifiedStudent = null;

            document
                .getElementById("studentCard")
                .hidden = true;

            document
                .getElementById("confirmTokensBtn")
                .disabled = true;

            showCheckoutError(
                await readError(
                    response,
                    "Could not identify this student."
                )
            );

            return;

        }


        identifiedStudent = await response.json();

        renderStudentCard();

    } catch (error) {

        console.error(
            "Student identification failed:",
            error
        );

        showCheckoutError(
            "Unable to reach the server."
        );

    } finally {

        button.textContent = "Identify student";

        button.disabled =
            !qrFile || !canSell();

    }

}


function renderStudentCard() {

    const student =
        identifiedStudent;

    const total =
        cartTotal();


    document
        .getElementById("studentName")
        .textContent =
            student.student_name;


    document
        .getElementById("studentRoll")
        .textContent =
            String(student.roll_no);


    document
        .getElementById("studentClass")
        .textContent =
            student.class_name || "—";


    document
        .getElementById("studentBalance")
        .textContent =
            `${student.tokens} tokens`;


    document
        .getElementById("studentCartTotal")
        .textContent =
            formatPrice(total);


    const note =
        document.getElementById("studentBalanceNote");

    const confirm =
        document.getElementById("confirmTokensBtn");


    if (Math.abs(total - Math.round(total)) > 1e-9) {

        note.textContent =
            "Token totals must be a whole number. Adjust the cart or use cash.";

        note.hidden = false;

        confirm.disabled = true;

    } else if (student.tokens < total) {

        note.textContent =
            `Not enough tokens: this student has ${student.tokens}, the cart needs ${total}.`;

        note.hidden = false;

        confirm.disabled = true;

    } else {

        note.hidden = true;

        confirm.disabled = !canSell();

        confirm.textContent =
            `Deduct ${total} tokens — complete purchase`;

    }


    document
        .getElementById("studentCard")
        .hidden = false;

}


// =================================
// CHECKOUT: SUBMIT
// =================================

async function submitCheckout(method) {

    if (submitting) {

        return;

    }


    if (!checkoutRequestId) {

        checkoutRequestId =
            createRequestId();

    }


    if (method === "TOKENS" && !qrFile) {

        showCheckoutError(
            "Choose the student's QR image first."
        );

        return;

    }


    clearCheckoutError();

    submitting = true;

    setSubmitBusy(true);


    try {

        const form = new FormData();

        form.append(
            "payload",
            JSON.stringify({
                payment_method: method,
                request_id: checkoutRequestId,
                items: cartEntries().map(entry => ({
                    window_item_id: entry.window_item_id,
                    quantity: entry.quantity
                })),
                cash_received: method === "CASH"
            })
        );


        if (method === "TOKENS") {

            form.append(
                "file",
                qrFile,
                qrFile.name || "student-qr.png"
            );

        }


        const response = await apiFetch(
            `/canteen/sessions/${sessionId}/checkout`,
            {
                method: "POST",
                body: form
            }
        );


        if (
            response.status === 401
            || response.status === 403
        ) {

            localStorage.removeItem("access_token");

            window.location.href = "/";

            return;

        }


        if (!response.ok) {

            showCheckoutError(
                await readError(
                    response,
                    "Checkout could not be completed."
                )
            );

            return;

        }


        const purchase =
            await response.json();

        showSuccess(purchase);

    } catch (error) {

        console.error(
            "Checkout failed:",
            error
        );

        showCheckoutError(
            "Unable to reach the server. The order was not recorded."
        );

    } finally {

        submitting = false;

        setSubmitBusy(false);

    }

}


function setSubmitBusy(busy) {

    const cash =
        document.getElementById("confirmCashBtn");

    const tokens =
        document.getElementById("confirmTokensBtn");


    cash.disabled = busy;

    tokens.disabled =
        busy || !identifiedStudent;


    if (busy) {

        cash.textContent = "Processing…";

    } else {

        cash.textContent =
            "Cash received — complete purchase";

    }

}


// =================================
// CHECKOUT: SUCCESS
// =================================

function showSuccess(purchase) {

    const rows = [

        summaryRow(
            "Purchase ID",
            purchase.purchase_id
        ),

        summaryRow(
            "Payment method",
            purchase.payment_method === "CASH"
                ? "Cash"
                : "Student tokens"
        )

    ];


    if (purchase.payment_method === "CASH") {

        rows.push(
            summaryRow(
                "Total received",
                formatPrice(purchase.total_amount)
            )
        );

    } else {

        rows.push(
            summaryRow(
                "Student",
                `${purchase.student_name} (Roll ${purchase.student_roll_no})`
            )
        );

        rows.push(
            summaryRow(
                "Tokens deducted",
                String(purchase.tokens_deducted)
            )
        );

        rows.push(
            summaryRow(
                "Remaining balance",
                String(purchase.balance_after)
            )
        );

    }


    rows.push(
        summaryRow(
            "Completed",
            formatDateTime(
                purchase.completed_at || purchase.created_at
            )
        )
    );


    document
        .getElementById("successDetails")
        .innerHTML =
            rows.join("");


    checkoutRequestId = null;

    showStep("success");

}


function processNextStudent() {

    cart.clear();

    checkoutRequestId = null;

    qrFile = null;

    identifiedStudent = null;


    const input =
        document.getElementById("qrFileInput");

    if (input) {

        input.value = "";

    }


    const overlay =
        document.getElementById("checkoutOverlay");

    if (overlay) {

        overlay.hidden = true;

    }

    document.body.classList.remove("no-scroll");

    resetCheckoutUi();

    renderMenu();

    renderCart();

}


// =================================
// HELPERS: SUMMARY / ERRORS
// =================================

function summaryHtml(entries) {

    return entries
        .map(entry => `
            <div class="summary-row">
                <span>
                    ${escapeHtml(entry.item_name)}
                    × ${entry.quantity}
                </span>
                <strong>
                    ${formatPrice(entry.line_total)}
                </strong>
            </div>
        `)
        .join("");

}


function summaryRow(label, value) {

    return `
        <div class="summary-row">
            <span>${escapeHtml(label)}</span>
            <strong>${escapeHtml(value)}</strong>
        </div>
    `;

}


function showCheckoutError(message) {

    const box =
        document.getElementById("checkoutError");

    box.textContent = message;

    box.hidden = false;

}


function clearCheckoutError() {

    const box =
        document.getElementById("checkoutError");

    box.textContent = "";

    box.hidden = true;

}


function setMessage(message, isError) {

    const box =
        document.getElementById("opsMessage");

    if (!message) {

        box.hidden = true;

        box.textContent = "";

        return;

    }

    box.textContent = message;

    box.className =
        `ops-message ${isError ? "error" : ""}`;

    box.hidden = false;

}


// =================================
// HELPERS: FORMAT
// =================================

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

        return "—";

    }

    return new Date(year, month - 1, day)
        .toLocaleDateString(
            "en-IN",
            {
                day: "numeric",
                month: "short",
                year: "numeric"
            }
        );

}


function formatTime(value) {

    const [hours, minutes] =
        String(value || "").split(":").map(Number);

    if (Number.isNaN(hours)) {

        return value || "—";

    }

    const suffix =
        hours >= 12 ? "PM" : "AM";

    const hour =
        hours % 12 || 12;

    return `${hour}:${String(minutes || 0).padStart(2, "0")} ${suffix}`;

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


function escapeHtml(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;

}


function createRequestId() {

    if (window.crypto && window.crypto.randomUUID) {

        return window.crypto.randomUUID();

    }

    return `req-${Date.now()}-${Math.random().toString(16).slice(2)}`;

}


// =================================
// EVENTS
// =================================

function bindEvents() {

    document
        .getElementById("menuGrid")
        .addEventListener("click", event => {

            const inc =
                event.target.closest("[data-inc]");

            const dec =
                event.target.closest("[data-dec]");

            if (inc) {

                changeQuantity(
                    Number(inc.dataset.inc),
                    1
                );

            }

            if (dec) {

                changeQuantity(
                    Number(dec.dataset.dec),
                    -1
                );

            }

        });


    document
        .getElementById("cartLines")
        .addEventListener("click", event => {

            const inc =
                event.target.closest("[data-inc]");

            const dec =
                event.target.closest("[data-dec]");

            const remove =
                event.target.closest("[data-remove]");

            if (inc) {

                changeQuantity(
                    Number(inc.dataset.inc),
                    1
                );

            }

            if (dec) {

                changeQuantity(
                    Number(dec.dataset.dec),
                    -1
                );

            }

            if (remove) {

                cart.delete(
                    Number(remove.dataset.remove)
                );

                renderMenu();

                renderCart();

            }

        });


    document
        .getElementById("clearCartBtn")
        .addEventListener("click", clearCart);


    document
        .getElementById("checkoutBtn")
        .addEventListener("click", openCheckout);


    document
        .getElementById("closeCheckoutBtn")
        .addEventListener("click", closeCheckout);


    document
        .getElementById("checkoutOverlay")
        .addEventListener("click", event => {

            if (event.target.id === "checkoutOverlay") {

                closeCheckout();

            }

        });


    document
        .querySelectorAll("[data-method]")
        .forEach(button => {

            button.addEventListener("click", () => {

                clearCheckoutError();

                if (button.dataset.method === "CASH") {

                    showCashStep();

                } else {

                    showTokensStep();

                }

            });

        });


    document
        .querySelectorAll("[data-back-method]")
        .forEach(button => {

            button.addEventListener("click", () => {

                clearCheckoutError();

                showStep("method");

            });

        });


    document
        .getElementById("confirmCashBtn")
        .addEventListener("click", () => {

            submitCheckout("CASH");

        });


    document
        .getElementById("confirmTokensBtn")
        .addEventListener("click", () => {

            submitCheckout("TOKENS");

        });


    document
        .getElementById("qrFileInput")
        .addEventListener("change", onQrFileChange);


    document
        .getElementById("identifyBtn")
        .addEventListener("click", identifyStudent);


    document
        .getElementById("nextStudentBtn")
        .addEventListener("click", processNextStudent);


    document
        .getElementById("closeWindowBtn")
        .addEventListener("click", closeWindow);

}


// =================================
// CLOSE WINDOW
// =================================

async function closeWindow() {

    if (!operations) {

        return;

    }


    const confirmed = window.confirm(
        "Close this window? Purchases will stop immediately and this cannot be undone."
    );

    if (!confirmed) {

        return;

    }


    try {

        const response = await apiFetch(
            `/canteen/windows/${operations.window_id}/close`,
            {
                method: "POST"
            }
        );


        if (!response.ok) {

            setMessage(
                await readError(
                    response,
                    "Could not close the window."
                ),
                true
            );

            return;

        }


        window.location.href =
            "/static/canteen_management.html";

    } catch (error) {

        console.error(
            "Failed to close window:",
            error
        );

        setMessage(
            "Unable to reach the server.",
            true
        );

    }

}
