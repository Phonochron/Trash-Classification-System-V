const input = document.querySelector("#image");
const preview = document.querySelector("#preview");
const placeholder = document.querySelector("#placeholder");
const status = document.querySelector("#status");
const button = input.form.querySelector('button[type="submit"]');
const dropArea = input.closest(".drop-area");
const clearPhoto = input.form.querySelector(".clear-photo");
const field = document.querySelector(".material-field");
let previewUrl;

dropArea.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropArea.classList.add("is-dragging");
});
dropArea.addEventListener("dragleave", (event) => {
    if (!dropArea.contains(event.relatedTarget)) dropArea.classList.remove("is-dragging");
});
dropArea.addEventListener("drop", (event) => {
    event.preventDefault();
    dropArea.classList.remove("is-dragging");
    const files = event.dataTransfer.files;
    if (files.length !== 1) {
        status.textContent = "Jatuhkan satu foto untuk dianalisis.";
        return;
    }
    input.files = files;
    input.dispatchEvent(new Event("change"));
});
clearPhoto.addEventListener("click", () => {
    input.value = "";
    input.dispatchEvent(new Event("change"));
    input.focus();
});

const motion = matchMedia("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)");
window.addEventListener("pointermove", (event) => {
    if (!motion.matches || event.pointerType !== "mouse") return;
    field.style.setProperty("--shift-x", `${(event.clientX / innerWidth - .5) * 30}px`);
    field.style.setProperty("--shift-y", `${(event.clientY / innerHeight - .5) * 24}px`);
}, { passive: true });
document.documentElement.addEventListener("pointerleave", () => {
    field.style.removeProperty("--shift-x");
    field.style.removeProperty("--shift-y");
});

input.addEventListener("change", () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = undefined;
    clearPhoto.hidden = true;
    const file = input.files[0];
    preview.hidden = true;
    preview.removeAttribute("src");
    placeholder.hidden = false;
    status.textContent = "";
    if (!file) return;

    if (file.size >= 4 * 1024 * 1024 || !/\.(jpe?g|png|bmp|webp)$/i.test(file.name)) {
        input.value = "";
        status.textContent = "Pilih gambar dengan format yang didukung dan ukuran di bawah 4 MB.";
        return;
    }

    clearPhoto.hidden = false;
    previewUrl = URL.createObjectURL(file);
    preview.src = previewUrl;
    preview.hidden = false;
    placeholder.hidden = true;
    status.textContent = file.name;
});

preview.addEventListener("error", () => {
    preview.hidden = true;
    placeholder.hidden = false;
    status.textContent = "Pratinjau gagal ditampilkan. Pilih foto lain jika analisis gagal.";
});

input.form.addEventListener("submit", () => {
    button.disabled = true;
    status.textContent = "Sedang menganalisis foto…";
});

window.addEventListener("pageshow", (event) => {
    button.disabled = false;
    if (event.persisted) status.textContent = input.files[0]?.name ?? "";
});
