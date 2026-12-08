const input = document.querySelector("#image");
const preview = document.querySelector("#preview");
const placeholder = document.querySelector("#placeholder");
const status = document.querySelector("#status");
const button = input.form.querySelector('button[type="submit"]');
const dropArea = input.closest(".drop-area");
const clearPhoto = input.form.querySelector(".clear-photo");
const field = document.querySelector(".material-field");
let previewUrl;

function selectImage(files) {
    input.files = files;
    input.dispatchEvent(new Event("change"));
}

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
    event.stopPropagation();
    selectImage(files);
});
document.addEventListener("paste", (event) => {
    if (event.target instanceof Element && event.target.closest('input:not([type="file"]), textarea, [contenteditable]:not([contenteditable="false"])')) return;
    const clipboard = event.clipboardData;
    if (!clipboard) return;
    const files = [...clipboard.files];
    const images = files.filter((file) => file.type.startsWith("image/"));
    if (!images.length) {
        const imageItem = [...clipboard.items].find((item) => item.kind === "file" && item.type.startsWith("image/"));
        const image = imageItem?.getAsFile();
        if (image) images.push(image);
    }
    if (!images.length) return;
    event.preventDefault();
    if (images.length !== 1) {
        status.textContent = "Tempel satu foto untuk dianalisis.";
        return;
    }
    const file = images[0];
    const extensions = { "image/jpeg": "jpg", "image/png": "png", "image/bmp": "bmp", "image/webp": "webp" };
    const extension = extensions[file.type];
    const transfer = new DataTransfer();
    transfer.items.add(extension ? new File([file], `gambar-tempel.${extension}`, { type: file.type }) : file);
    selectImage(transfer.files);
});
clearPhoto.addEventListener("click", () => {
    input.value = "";
    input.dispatchEvent(new Event("change"));
    input.focus();
});

const motion = matchMedia("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)");
const pieces = [...field.querySelectorAll(".material")];
let anchors, pointer, frame;

function measurePieces() {
    anchors = pieces.map((piece) => ({
        x: piece.offsetLeft + piece.offsetWidth / 2,
        y: piece.offsetTop + piece.offsetHeight / 2,
    }));
}

function updateBackdrop() {
    frame = undefined;
    pieces.forEach((piece, index) => {
        const anchor = anchors[index];
        const dx = pointer ? anchor.x - pointer.x : 0;
        const dy = pointer ? anchor.y - pointer.y : 0;
        const distance = Math.hypot(dx, dy);
        const force = pointer ? Math.max(0, 1 - distance / 290) : 0;
        const scale = 68 * force * force / Math.max(distance, 30);
        piece.style.setProperty("--shift-x", `${dx * scale}px`);
        piece.style.setProperty("--shift-y", `${dy * scale}px`);
        piece.style.setProperty("--tilt", `${dx / Math.max(distance, 30) * force * 16}deg`);
    });
}

function scheduleBackdrop() {
    if (frame === undefined) frame = requestAnimationFrame(updateBackdrop);
}

measurePieces();
window.addEventListener("resize", measurePieces);
window.addEventListener("pointermove", (event) => {
    if (!motion.matches || event.pointerType !== "mouse") return;
    pointer = { x: event.clientX, y: event.clientY };
    scheduleBackdrop();
}, { passive: true });

function resetBackdrop() {
    pointer = undefined;
    scheduleBackdrop();
}

document.documentElement.addEventListener("pointerleave", resetBackdrop);
motion.addEventListener("change", resetBackdrop);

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
