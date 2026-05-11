let curriculum = null;

async function generate() {
  console.log("Generate clicked");

  const skill = document.getElementById("skill").value;
  const level = document.getElementById("level").value;
  const semesters = document.getElementById("semesters").value;
  const hours = document.getElementById("hours").value;

  if (!skill || !level || !semesters || !hours) {
    alert("Please fill all fields");
    return;
  }

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        skill, level, semesters, hours
      })
    });

    const data = await res.json();
    curriculum = data;

    display(data);
    document.getElementById("downloadBtn").disabled = false;

  } catch (error) {
    alert("Error generating curriculum");
    console.error(error);
  }
}

function display(data) {
  let html = `<h2>${data.program_name}</h2>`;

  data.semesters.forEach(sem => {
    html += `<h3>Semester ${sem.semester}</h3>`;
    sem.courses.forEach(course => {
      html += `<b>${course.course_name}</b><br>`;
      html += `${course.description}<br>`;
      course.topics.forEach(t => html += `• ${t}<br>`);
    });
  });

  document.getElementById("output").innerHTML = html;
}

async function download() {

  if (!curriculum) {
    alert("Generate curriculum first!");
    return;
  }

  const res = await fetch("/download", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(curriculum)
  });

  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "coding_curriculum.pdf";
  a.click();
}
