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
    const response = await fetch("/process", {
        method: "POST",
        body: formData
    });

    const result = await response.json();

    processed.src = "data:image/png;base64," + result.image;
    instructions.textContent = result.instructions;

    console.log(result);
    console.log(processed);
    console.log(processed.src);




});

