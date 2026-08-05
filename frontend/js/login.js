const button = document.getElementById("loginBtn");

button.addEventListener("click", async ()=>{

    const role = document.getElementById("role").value;

    const username = document.getElementById("username").value;

    const password = document.getElementById("password").value;

    const response = await fetch("/login",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            role:role,

            username:username,

            password:password

        })

    });

    const data = await response.json();

if (data.role === "admin") {

    localStorage.setItem(
        "access_token",
        data.access_token
    );

    window.location.href =
        "/static/admin_dashboard.html";
}
if (data.role === "teacher") {
    localStorage.setItem(
    "access_token",
    data.access_token
);

    window.location.href = "/static/teacher_dashboard.html"
}
if (data.role === "student") {
   localStorage.setItem(
    "access_token",
    data.access_token
   );
   window.location.href="/static/student_dashboard.html"
}
if (data.role === "parent") {
   localStorage.setItem(
    "access_token",
    data.access_token
   );
   window.location.href="/static/parent_dashboard.html"
}
else {
    document.getElementById("message").innerText = data.message;
}
});