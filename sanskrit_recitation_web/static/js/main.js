document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("recitationForm");
    const fileInput = document.getElementById("verse_file");

    if (fileInput) {
        fileInput.addEventListener("change", () => {
            const chosen = fileInput.files && fileInput.files[0] ? fileInput.files[0].name : "";
            if (chosen) {
                fileInput.title = `Selected file: ${chosen}`;
            }
        });
    }

    if (form) {
        form.addEventListener("submit", (event) => {
            const textArea = document.getElementById("verse_text");
            const hasText = textArea && textArea.value.trim().length > 0;
            const hasFile = fileInput && fileInput.files && fileInput.files.length > 0;

            if (!hasText && !hasFile) {
                event.preventDefault();
                alert("Please provide Sanskrit text or upload a .txt file.");
            }
        });
    }
});
