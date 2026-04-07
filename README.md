# Taller: Diario Virtual Interactivo con Listas Dobles (Python Backend) 📔

Este proyecto es una implementación avanzada de un **Diario Virtual** que simula un cuaderno físico. La característica principal es que la estructura de datos (**Lista Doblemente Enlazada**) reside íntegramente en el **servidor Python**, demostrando una arquitectura cliente-servidor para la gestión de datos dinámicos.

## 🧠 Explicación Técnica: Listas Dobles

En este taller, hemos aplicado el concepto de **Listas Doblemente Enlazadas** para resolver el problema de la navegación y edición de un diario:

1.  **Nodos de Página**: Cada página del diario es un objeto en Python (`PageNode`) que contiene los datos (fecha, texto, imagen) y dos punteros: `next` (siguiente) y `prev` (anterior).
2.  **Eficiencia de Navegación**: A diferencia de un arreglo donde para ir al anterior tendríamos que conocer el índice, aquí la navegación es **natural**: simplemente seguimos la referencia `self.current.next` o `self.current.prev`. Esto es una operación de tiempo constante **$O(1)$**.
3.  **Gestión Dinámica**: Al eliminar una página, el servidor simplemente reasigna los punteros de los nodos vecinos. No hay necesidad de reordenar o desplazar elementos en la memoria, lo que hace que el sistema sea escalable.
4.  **Persistencia**: La lista se serializa y se guarda en un archivo `diary_data.json`, lo que permite que el diario conserve sus páginas incluso si se reinicia el servidor o se refresca la página con **F5**.

## 🚀 Guía de Uso

1.  **Requisitos**:
    - Instalar Flask: `pip install flask`
2.  **Ejecución**:
    - Ve a la carpeta `backend/` y ejecuta: `python app.py`
    - Abre en tu navegador: `http://127.0.0.1:5000`
3.  **Modos de Uso**:
    - **Modo Lectura (Predeterminado)**: Verás tu diario con una fuente elegante. No hay cuadros de texto ni botones de carga, permitiéndote disfrutar de tus recuerdos.
    - **Modo Edición**: Haz clic en **"✍️ Editar Página"**. Aquí podrás cambiar la fecha, escribir tus pensamientos o subir una imagen/video desde tu computadora.
    - **Navegación**: Usa las flechas en la parte inferior para "hojear" el cuaderno. El sistema consultará al servidor en tiempo real para traerte la página correcta usando punteros manuales.
    - **Nueva Página**: Pulsa el botón de destellos ✨ para añadir una nueva hoja al final de tu diario.

## 📂 Estructura de Archivos
- `backend/app.py`: Contiene las clases `Node` y `DoublyLinkedList` en Python y la API Flask.
- `backend/uploads/`: Carpeta donde se guardan tus imágenes locales.
- `frontend/index.html`: Interfaz con sistema de doble modo (Lectura/Edición).
- `frontend/style.css`: Estilos premium con estética de cuaderno real.
- `frontend/script.js`: Controlador que comunica la interfaz con la lógica de Python.
