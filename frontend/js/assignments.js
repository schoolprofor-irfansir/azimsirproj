document.addEventListener("DOMContentLoaded", () => {

    loadAssignments();

});


async function loadAssignments(){

    const params =
        new URLSearchParams(window.location.search);

    const subjectClassId =
        params.get("subject_class_id");

    const token =
        localStorage.getItem("access_token");


    const response =
        await fetch(
            `/student/assignments/subject-class/${subjectClassId}`,
            {
                headers:{
                    Authorization:`Bearer ${token}`
                }
            }
        );


    if(!response.ok){

        if(response.status === 401 || response.status === 403){

            localStorage.removeItem("access_token");

            window.location.href = "/";

            return;

        }

        alert("Failed to load assignments.");

        return;

    }


    const data =
        await response.json();


    const container =
        document.getElementById("assignmentsContainer");


    container.innerHTML = "";


    if(data.length === 0){

        container.innerHTML = `

            <div class="assignment-card">

                <h3>No Assignments</h3>

                <p>
                    There are no assignments for this chapter.
                </p>

            </div>

        `;

        return;

    }


    document.getElementById("chapterTitle").innerText =
        data[0].chapter_name;


    data.forEach(assignment => {

        let statusText;


        if(assignment.status === "pending"){

            statusText = "🟡 Pending";

        }

        else if(assignment.status === "submitted"){

            statusText = "🟠 Submitted";

        }

        else if(assignment.status === "approved"){

            statusText = "🟢 Approved";

        }

        else if(assignment.status === "rejected"){

            statusText = "🔴 Rejected";

        }

        else{

            statusText = assignment.status;

        }


        container.innerHTML += `

            <div class="assignment-card">

                <h3>
                    ${assignment.chapter_name}
                </h3>

                <p class="assignment-status">

                    Status:
                    ${statusText}

                </p>

                <p>

                    Assigned:
                    ${formatDate(assignment.assigned_at)}

                </p>

                ${
                    assignment.submitted_at
                    ?
                    `
                    <p>
                        Submitted:
                        ${formatDate(assignment.submitted_at)}
                    </p>
                    `
                    :
                    ""
                }

                <div class="assignment-actions">

                    <button
                        onclick="viewWorksheet(${assignment.chapter_id})"
                    >
                        View Worksheet
                    </button>

                ${
                    assignment.status === "pending" ||
                    assignment.status === "failed"
                    ?
                    `
                    <button
                        onclick="submitAssignment(${assignment.id})"
                    >
                        ${
                            assignment.status === "failed"
                            ? "Retry Assignment"
                            : "Submit Assignment"
                        }
                    </button>
                    `
                    :
                    ""
                }

                </div>

            </div>

        `;

    });

}


function formatDate(dateString){

    const date =
        new Date(dateString);

    return date.toLocaleString();

}


function viewWorksheet(chapterId){
    window.location.href = 
        `/chapter/${chapterId}/worksheet/download`
}


async function submitAssignment(assignmentId){

    const input =
        document.createElement("input");

    input.type = "file";

    input.multiple = true;

    input.accept = ".pdf,.jpg,.jpeg,.png";

    input.onchange = async function(){

        const files = input.files;

        if(files.length === 0){
            return;
        }

        const formData =
            new FormData();

        for(const file of files){

            formData.append(
                "files",
                file
            );

        }

        const token =
            localStorage.getItem("access_token");

        const response =
            await fetch(
                `/student/assignments/${assignmentId}/submit`,
                {
                    method: "POST",

                    headers:{
                        Authorization:`Bearer ${token}`
                    },

                    body: formData
                }
            );

        if(!response.ok){

            const error =
                await response.json();

            alert(
                error.detail ||
                "Failed to submit assignment."
            );

            return;

        }

        const data =
            await response.json();


        console.log(data);

        alert(
            "Assignment uploaded successfully!"
        );

        loadAssignments();

    };
    input.click();
}


function goBack(){

    window.location.href =
        "/static/assignment_chapters.html";

}