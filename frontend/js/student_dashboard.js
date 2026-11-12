document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});


// =================================
// LOAD DASHBOARD
// =================================

async function loadDashboard() {

    const token =
        localStorage.getItem("access_token");


    if (!token) {

        window.location.href = "/";

        return;
    }


    try {

        const response =
            await fetch("/student/dashboard", {

                headers: {
                    Authorization:
                        `Bearer ${token}`
                }

            });


        if (!response.ok) {

            localStorage.removeItem(
                "access_token"
            );

            window.location.href = "/";

            return;
        }


        const data =
            await response.json();


        document
            .getElementById("studentName")
            .innerText =
                `Welcome, ${data.student_name}`;


        document
            .getElementById("qrStudentName")
            .innerText =
                data.student_name;


        document
            .getElementById("studentTokenBalance")
            .innerText =
                String(data.tokens ?? 0);


        await Promise.all([
            loadStudentQr(),
            loadPurchaseHistory()
        ]);


    } catch (error) {

        console.error(
            "Dashboard loading error:",
            error
        );

    }

}


// =================================
// YOUR QR
// =================================

let studentQrObjectUrl = null;


function scrollToQr() {

    const section =
        document.getElementById("yourQrSection");

    if (section) {

        section.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }

}


async function loadStudentQr() {

    const token =
        localStorage.getItem("access_token");

    const image =
        document.getElementById("studentQrImage");

    const loading =
        document.getElementById("studentQrLoading");

    try {

        const response =
            await fetch("/student/qr", {

                headers: {
                    Authorization:
                        `Bearer ${token}`
                }

            });


        if (!response.ok) {

            loading.innerText =
                "Could not load your QR code.";

            return;

        }


        const blob =
            await response.blob();


        if (studentQrObjectUrl) {

            URL.revokeObjectURL(
                studentQrObjectUrl
            );

        }


        studentQrObjectUrl =
            URL.createObjectURL(blob);


        image.src =
            studentQrObjectUrl;

        image.hidden = false;

        loading.hidden = true;


        const download =
            document.getElementById(
                "studentQrDownload"
            );

        download.href =
            studentQrObjectUrl;

        download.download =
            "brightloop-student-qr.png";

        download.hidden = false;

    } catch (error) {

        console.error(
            "QR loading error:",
            error
        );

        loading.innerText =
            "Could not load your QR code.";

    }

}


// =================================
// PURCHASE HISTORY
// =================================

async function loadPurchaseHistory() {

    const token =
        localStorage.getItem("access_token");

    const tbody =
        document.getElementById("purchaseTableBody");

    const empty =
        document.getElementById("purchaseEmpty");

    try {

        const response =
            await fetch("/student/purchases", {

                headers: {
                    Authorization:
                        `Bearer ${token}`
                }

            });


        if (!response.ok) {

            empty.innerText =
                "Could not load your purchase history.";

            empty.hidden = false;

            return;

        }


        const purchases =
            await response.json();


        if (purchases.length === 0) {

            tbody.innerHTML = "";

            empty.innerText = "No purchases yet.";

            empty.hidden = false;

            return;

        }


        empty.hidden = true;


        tbody.innerHTML =
            purchases
                .map(purchase => `
                    <tr>
                        <td class="payment-id-cell">
                            ${escapeHtml(purchase.payment_id)}
                        </td>
                        <td>${escapeHtml(purchase.amount)}</td>
                        <td>${escapeHtml(purchase.tokens)}</td>
                        <td>
                            ${statusBadge(purchase.status)}
                        </td>
                        <td>${formatDateTime(purchase.created_at)}</td>
                    </tr>
                `)
                .join("");

    } catch (error) {

        console.error(
            "Purchase history error:",
            error
        );

        empty.innerText =
            "Could not load your purchase history.";

        empty.hidden = false;

    }

}


function statusBadge(status) {

    const labels = {
        COMPLETED: "Completed",
        PROCESSING: "Processing",
        CANCELLED: "Cancelled",
        FAILED: "Expired"
    };

    const key =
        String(status || "").toLowerCase();

    return `
        <span class="status-badge status-${key}">
            ${escapeHtml(labels[status] || status)}
        </span>
    `;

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


// =================================
// NOTES
// =================================

function goToNotes() {

    localStorage.setItem(
        "subjects_destination",
        "notes"
    );

    window.location.href =
        "/static/subjects.html";

}


// =================================
// WORKSHEETS
// =================================

function goToWorksheets() {

    localStorage.setItem(
        "subjects_destination",
        "worksheets"
    );

    window.location.href =
        "/static/subject_worksheets.html";

}


// =================================
// ASSIGNMENTS
// =================================

function goToAssignments() {

    localStorage.setItem(
        "subjects_destination",
        "assignments"
    );

    window.location.href =
        "/static/subjects.html";

}


// =================================
// GET FOOD
// =================================

function getFood() {

    alert("Get Food is coming soon.");

}


// =================================
// LOGOUT
// =================================

function logout() {

    localStorage.removeItem(
        "access_token"
    );

    window.location.href = "/";

}