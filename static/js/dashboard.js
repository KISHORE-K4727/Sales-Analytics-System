const sidebar = document.getElementById("sidebar");
const sidebarToggle = document.getElementById("sidebarToggle");
const dropZone = document.getElementById("dropZone");
const datasetInput = document.getElementById("datasetInput");
const uploadStatus = document.getElementById("uploadStatus");

if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
}

if (dropZone && datasetInput && uploadStatus) {
    ["dragenter", "dragover"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.add("drag-over");
        });
    });

    ["dragleave", "drop"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.remove("drag-over");
        });
    });

    dropZone.addEventListener("drop", (event) => {
        const file = event.dataTransfer.files[0];
        if (file) {
            datasetInput.files = event.dataTransfer.files;
            uploadStatus.textContent = `Selected: ${file.name}`;
        }
    });

    datasetInput.addEventListener("change", () => {
        const file = datasetInput.files[0];
        uploadStatus.textContent = file ? `Selected: ${file.name}` : "No file selected";
    });
}

