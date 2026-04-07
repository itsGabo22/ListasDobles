/**
 * LÓGICA DEL DIARIO VIRTUAL INTERACTIVO
 * La estructura de Lista Doblemente Enlazada está en el Servidor (Python)
 */

// Elementos de Lectura
const readMode = document.getElementById('read-mode');
const viewDate = document.getElementById('view-date');
const viewText = document.getElementById('view-text');
const viewMedia = document.getElementById('view-media');

// Elementos de Edición
const editMode = document.getElementById('edit-mode');
const dateInput = document.getElementById('page-date');
const textInput = document.getElementById('page-text');
const mediaInput = document.getElementById('page-media');
const urlInputContainer = document.getElementById('url-input-container');

// Botones y Controles
const editBtn = document.getElementById('edit-btn');
const saveBtn = document.getElementById('save-btn');
const addBtn = document.getElementById('add-btn');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const pageCounter = document.getElementById('page-counter');
const fileInput = document.getElementById('file-input');

let isEditing = false; // Yo uso esta variable para controlar el estado de la UI

// --- FUNCIONES DE COMUNICACIÓN CON EL SERVIDOR ---

async function fetchCurrentPage() {
    const response = await fetch('/api/page');
    const result = await response.json();
    if (result.data) {
        renderPage(result);
    }
}

function renderPage(result) {
    const data = result.data;
    
    // Llenar datos de lectura
    viewDate.innerText = data.date;
    viewText.innerText = data.content || "Esta página está vacía...";
    
    // Llenar datos de edición
    dateInput.value = data.date;
    textInput.value = data.content;
    mediaInput.value = data.media_url;

    // Renderizar Multimedia (en ambos modos)
    renderMedia(data.media_url);

    // Actualizar controles de navegación
    pageCounter.innerText = `Página ${result.index} de ${result.total}`;
    prevBtn.disabled = !result.has_prev;
    nextBtn.disabled = !result.has_next;

    // Yo me aseguro de que estemos en modo lectura al cambiar de página
    setMode(false);
}

function renderMedia(url) {
    viewMedia.innerHTML = "";
    if (url) {
        const isVideo = url.match(/\.(mp4|webm|ogg)$/i);
        const element = isVideo ? `<video src="${url}" controls></video>` : `<img src="${url}">`;
        viewMedia.innerHTML = element;
        urlInputContainer.style.display = 'none';
    } else {
        urlInputContainer.style.display = 'block';
    }
}

function setMode(editing) {
    isEditing = editing;
    if (isEditing) {
        readMode.style.display = 'none';
        editMode.style.display = 'block';
        editBtn.style.display = 'none';
        saveBtn.style.display = 'inline-block';
    } else {
        readMode.style.display = 'block';
        editMode.style.display = 'none';
        editBtn.style.display = 'inline-block';
        saveBtn.style.display = 'none';
    }
}

// --- EVENT LISTENERS ---

editBtn.addEventListener('click', () => setMode(true));

saveBtn.addEventListener('click', async () => {
    const data = {
        date: dateInput.value,
        content: textInput.value,
        media_url: mediaInput.value
    };
    
    await fetch('/api/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
    
    setMode(false);
    fetchCurrentPage();
});

addBtn.addEventListener('click', async () => {
    const response = await fetch('/api/add', { method: 'POST' });
    renderPage(await response.json());
    setMode(true); // Entro en edición para la nueva página
});

document.getElementById('remove-btn').addEventListener('click', async () => {
    if (confirm("¿Borrar esta página del diario?")) {
        const response = await fetch('/api/remove', { method: 'DELETE' });
        renderPage(await response.json());
    }
});

prevBtn.addEventListener('click', async () => {
    const response = await fetch('/api/prev', { method: 'POST' });
    renderPage(await response.json());
});

nextBtn.addEventListener('click', async () => {
    const response = await fetch('/api/next', { method: 'POST' });
    renderPage(await response.json());
});

// Manejo de subida de archivos
document.getElementById('upload-trigger').addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    const response = await fetch('/api/upload', { method: 'POST', body: formData });
    const result = await response.json();
    
    if (result.success) {
        mediaInput.value = result.media_url;
        renderMedia(result.media_url);
    }
});

// Inicio la app
fetchCurrentPage();
