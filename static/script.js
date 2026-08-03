console.log("script.js loaded");

const input = document.getElementById("imageUpload");
const button = document.getElementById("runButton");

const original = document.getElementById("originalImage");
const processed = document.getElementById("outputImage");

const instructions = document.getElementById("instructions");

input.addEventListener("change", () => {

    const file = input.files[0];

    if (!file)
        return;

    original.src = URL.createObjectURL(file);
    console.log("Original image loaded:", original.src);

});

button.addEventListener("click", async () => {
    console.log("Run button clicked");

    const file = input.files[0];

    if (!file) {
        alert("Select an image first.");
        return;
    }

    const formData = new FormData();
    formData.append("image", file);
    formData.append("num_drills", document.getElementById("num_drills").value);
    formData.append("num_colors", document.getElementById("num_colors").value);
    formData.append("rm_background", document.getElementById("rm_background").checked);
    formData.append("pixelated_background", document.getElementById("pixelated_background").checked);
    formData.append("add_gridlines", document.getElementById("add_gridlines").checked);
    console.log("FormData prepared with image:", file.name);
    
    // Run main code
    const response = await fetch("/process", {
        method: "POST",
        body: formData
    });

    const result = await response.json();

    // Display/process results
    processed.src = "data:image/png;base64," + result.image;
    const list = document.getElementById("instructionList");

    // Get the text instructions
    list.innerHTML = "";

    result.instructions.forEach(step => {

        const p = document.createElement("p");
        p.textContent = step;

        list.appendChild(p);

    });

    //Get the table instructions
    const table = document.getElementById("resultTable");

    const thead = table.querySelector("thead");
    const tbody = table.querySelector("tbody");


    thead.innerHTML = "";
    tbody.innerHTML = "";


    // Header row

    const headerRow = document.createElement("tr");

    result.table.headers.forEach(header => {

        const th = document.createElement("th");
        th.textContent = header;

        headerRow.appendChild(th);

    });

    thead.appendChild(headerRow);


    // Data rows

    result.table.rows.forEach(row => {

        const tr = document.createElement("tr");

        row.forEach(value => {

            const td = document.createElement("td");
            td.textContent = value;

            tr.appendChild(td);

        });

        tbody.appendChild(tr);

    });



});

