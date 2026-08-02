document.addEventListener("DOMContentLoaded", loadDashboard);

async function loadDashboard() {

    const token = localStorage.getItem("access_token");

    const response = await fetch("/admin/dashboard", {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (!response.ok) {
        window.location.href = "/";
        return;
    }

    const data = await response.json();

    console.log(data.admin_name);
}

document
.getElementById("studentCard")
.addEventListener("click",()=>{

    window.location.href="/static/students.html";

});


document
.getElementById("studentsBtn")
.addEventListener("click",()=>{

    window.location.href="/static/students.html";

});


document
.getElementById("teachersBtn")
.addEventListener("click",()=>{

    window.location.href="/static/teachers.html";

});

document
.getElementById("teacherCard")
.addEventListener("click",()=>{

    window.location.href="/static/teachers.html";

});


document
.getElementById("parentsBtn")
.addEventListener("click",()=>{

    alert("Parent module coming soon.");

});


document
.getElementById("canteenBtn")
.addEventListener("click",()=>{

    alert("Canteen module coming soon.");

});


document
.getElementById("logoutBtn")
.addEventListener("click",()=>{

    window.location.href="/";

});