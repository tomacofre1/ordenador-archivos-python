 # 🧹 Ordenador Automático de Archivos (Python)

    Aplicación de escritorio en Python (**100% librería estándar**, sin instalar dependencias externas) para ordenar automáticamente
    carpetas como **Descargas** o **Escritorio** clasificando los archivos por tipo.

    ## Características

    - **Interfaz visual simple:** ventana con botones grandes para elegir carpeta (**Descargas**, **Escritorio** u otra).
    - **Vista previa (sin riesgo):** muestra exactamente qué archivos se moverían y a qué carpeta antes de tocar nada.
    - **Deshacer último orden:** guarda el historial de movimientos en `.ordenador_historial.json` para devolver los archivos a su
    lugar original con un clic.
    - **Seguro por defecto:**
      - Nunca borra ni sobrescribe archivos (si ya existe uno con el mismo nombre, lo renombra como `archivo (1).ext`).
      - Ignora carpetas existentes, accesos directos (`.lnk`, `.url`), descargas incompletas (`.crdownload`, `.part`) y archivos
      ocultos/del sistema.
    - **También funciona desde terminal** para automatizaciones rápidas.

    ## Categorías incluidas

    | Carpeta | Extensiones |
    | --- | --- |
    | `Imágenes` | `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg`, `.bmp`, `.ico`, `.heic` |
    | `Documentos` | `.pdf`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt`, `.xls`, `.xlsx`, `.csv`, `.ppt`, `.pptx`, `.md` |
    | `Videos` | `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.webm` |
    | `Música` | `.mp3`, `.wav`, `.flac`, `.aac`, `.ogg`, `.m4a` |
    | `Comprimidos` | `.zip`, `.rar`, `.7z`, `.tar`, `.gz` |
    | `Instaladores` | `.exe`, `.msi`, `.msix`, `.bat` |
    | `Código` | `.py`, `.pyw`, `.js`, `.ts`, `.html`, `.css`, `.json`, `.sql` |
    | `Otros` | Cualquier otro archivo suelto |

    ## Cómo descargarla y usarla (paso a paso)

    1. **Requisito único:** tener **Python 3.10+** instalado (en Windows se descarga gratis desde
    [python.org/downloads](https://www.python.org/downloads/) y ya incluye `tkinter`, no hace falta instalar librerías extra).
    2. **Descarga el proyecto:** arriba a la derecha haz clic en el botón verde **`<> Code`** → **`Download ZIP`**.
    3. **Descomprime el archivo:** haz clic derecho sobre el `.zip` descargado → **Extraer todo...** y entra a la carpeta extraída.
    4. **Ábrelo:**
       - **En Windows:** haz doble clic en **`Iniciar Ordenador.bat`** *(si Windows muestra un aviso por haberlo descargado de
       internet, pulsa **Más información → Ejecutar de todas formas**)*.
       - **Desde terminal (Windows, Mac o Linux):**
         ```bash
         python app.py
         ```
    5. **Dentro de la ventana:**
       - Elige la carpeta (**Descargas**, **Escritorio** o **Otra carpeta...**).
       - Presiona **👁️ Vista previa (no mueve nada)** para revisar qué cambiaría.
       - Presiona **✨ Ordenar ahora** para clasificar todo (y si quieres volver atrás, usa **↩️ Deshacer último orden**).

    ### Uso opcional desde consola

    ```bash
    python organizer.py --carpeta "C:\Users\TuUsuario\Downloads" --simular
    python organizer.py --carpeta "C:\Users\TuUsuario\Downloads"
    python organizer.py --carpeta "C:\Users\TuUsuario\Downloads" --deshacer
    ```

    ## Pruebas automáticas

    ```bash
    python -m unittest discover -s tests -v
    ```
