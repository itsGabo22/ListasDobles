from flask import Flask, send_from_directory, request, jsonify
from werkzeug.utils import secure_filename
import os
import json

app = Flask(__name__)

# Configuración de carpetas para archivos y multimedia
UPLOAD_FOLDER = 'uploads'
DATA_FILE = 'diary_data.json'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Yo me aseguro de que la carpeta de subidas exista al iniciar
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- CLASES DE ESTRUCTURA DE DATOS (PYTHON) ---

class PageNode:
    def __init__(self, date, content, media_url):
        # Cada nodo guarda los datos de la página y punteros a sus vecinos
        self.value = {
            "date": date,
            "content": content,
            "media_url": media_url
        }
        self.next = None
        self.prev = None

    def serialize(self):
        # Convierto el nodo a un diccionario para poder enviarlo como JSON al frontend
        return self.value

class DoublyLinkedList:
    def __init__(self):
        # Inicializo mi lista vacía
        self.head = None
        self.tail = None
        self.current = None
        self.length = 0

    def append(self, date, content, media_url):
        new_node = PageNode(date, content, media_url)
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            # Aquí reconecto el puntero 'next' del antiguo final al nuevo nodo
            self.tail.next = newNode = new_node
            new_node.prev = self.tail
            self.tail = new_node
        
        self.length += 1
        self.current = new_node
        return new_node

    def remove_current(self):
        if not self.current:
            return False

        node_to_remove = self.current

        if self.length == 1:
            self.head = None
            self.tail = None
            self.current = None
        elif node_to_remove == self.head:
            self.head = self.head.next
            self.head.prev = None
            self.current = self.head
        elif node_to_remove == self.tail:
            self.tail = self.tail.prev
            self.tail.next = None
            self.current = self.tail
        else:
            # Es un nodo intermedio, así que yo "salto" el nodo reconectando sus vecinos
            before = node_to_remove.prev
            after = node_to_remove.next
            before.next = after
            after.prev = before
            self.current = after

        self.length -= 1
        return True

    def go_next(self):
        if self.current and self.current.next:
            self.current = self.current.next
            return True
        return False

    def go_prev(self):
        if self.current and self.current.prev:
            self.current = self.current.prev
            return True
        return False

    def get_current_index(self):
        index = 1
        temp = self.head
        while temp and temp != self.current:
            temp = temp.next
            index += 1
        return index

# --- PERSISTENCIA Y LÓGICA DE NEGOCIO ---

diary = DoublyLinkedList()

def save_to_file():
    # Yo guardo toda la lista en un archivo JSON para que no se borre al cerrar el servidor
    data_list = []
    temp = diary.head
    while temp:
        data_list.append(temp.value)
        temp = temp.next
    
    # También guardo cuál es la página que el usuario estaba viendo
    current_idx = diary.get_current_index() if diary.current else 0
    
    with open(DATA_FILE, 'w') as f:
        json.dump({"pages": data_list, "current_idx": current_idx}, f)

def load_from_file():
    # Cargo los datos del archivo JSON si existe
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            for page in data["pages"]:
                diary.append(page["date"], page["content"], page["media_url"])
            
            # Reposiciono el puntero 'current' donde estaba
            diary.current = diary.head
            for _ in range(data.get("current_idx", 1) - 1):
                if diary.current and diary.current.next:
                    diary.current = diary.current.next
    else:
        # Si es la primera vez, añado una página de inicio
        diary.append("2026-04-07", "Bienvenido a tu diario con lógica en el servidor.", "")

# Cargo los datos al iniciar el script
load_from_file()

# --- RUTAS DE LA API ---

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('../frontend', path)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    # Sirvo las imágenes que el usuario subió desde su PC
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/api/page', methods=['GET'])
def get_current_page():
    if not diary.current:
        return jsonify({"error": "No hay páginas"}), 404
        
    return jsonify({
        "data": diary.current.serialize(),
        "index": diary.get_current_index(),
        "total": diary.length,
        "has_next": diary.current.next is not None,
        "has_prev": diary.current.prev is not None
    })

@app.route('/api/update', methods=['POST'])
def update_page():
    # Actualizo el contenido de la página actual
    if diary.current:
        data = request.json
        diary.current.value["date"] = data.get("date")
        diary.current.value["content"] = data.get("content")
        diary.current.value["media_url"] = data.get("media_url")
        save_to_file()
        return jsonify({"success": True})
    return jsonify({"error": "No hay página actual"}), 400

@app.route('/api/next', methods=['POST'])
def next_page():
    diary.go_next()
    save_to_file()
    return get_current_page()

@app.route('/api/prev', methods=['POST'])
def prev_page():
    diary.go_prev()
    save_to_file()
    return get_current_page()

@app.route('/api/add', methods=['POST'])
def add_page():
    diary.append("2026-04-07", "", "")
    save_to_file()
    return get_current_page()

@app.route('/api/remove', methods=['DELETE'])
def remove_page():
    diary.remove_current()
    save_to_file()
    return get_current_page()

@app.route('/api/upload', methods=['POST'])
def upload_file():
    # Aquí manejo la subida de archivos desde el ordenador del usuario
    if 'file' not in request.files:
        return jsonify({"error": "No se envió ningún archivo"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Nombre de archivo vacío"}), 400

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Guardo la ruta para que el frontend pueda mostrarla
        media_url = f"/uploads/{filename}"
        if diary.current:
            diary.current.value["media_url"] = media_url
            save_to_file()
            return jsonify({"success": True, "media_url": media_url})
            
    return jsonify({"error": "Error al subir archivo"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
