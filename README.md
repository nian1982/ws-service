# solid-ws-core

Comunicación en tiempo real entre servidor y navegadores sin recargar la página.

Útil para: bloqueo de archivos, avance de carga/descarga, notificaciones
en vivo, dashboards en tiempo real, chat, colaboración, etc.

---

## Requisitos

- Python ≥ 3.11
- No necesita dependencias externas (solo usa librerías propias de Python)

---

## Cómo instalarlo en requirements.txt

Agrega **una** de estas dos líneas a tu archivo `requirements.txt`:

### Opción A — Ruta relativa (recomendada para desarrollo)

Usa esta cuando `solid-ws-core` está al mismo nivel que tu proyecto:

```txt
solid-ws-core @ file:../solid-ws-core
```

Funciona sin importar en qué carpeta esté tu proyecto (no necesitas
cambiar rutas absolutas al moverlo o compartirlo).

### Opción B — Desde GitHub (cuando el paquete esté publicado)

```txt
solid-ws-core @ git+https://github.com/tu-org/solid-ws-core.git@v0.1.0
```

Cambia `tu-org` por el nombre de tu organización/usuario en GitHub
y `v0.1.0` por la versión que quieras usar.

### Opción C — Desarrollo local con pip editable

Si estás desarrollando y quieres que los cambios se vean al instante:

```bash
pip install -e ruta/hacia/solid-ws-core
```

Esto lo instala en "modo editable": cualquier cambio que hagas en el
código del core se refleja sin necesidad de reinstalar.

---

## Cómo ejecutar el proyecto completo

### Backend (FastAPI)

Todos los comandos se ejecutan dentro de la carpeta `back/`.

```bash
# 1. Ir a la carpeta del backend
cd back

# 2. Crear un entorno virtual (solo la primera vez)
python -m venv .venv

# 3. Activar el entorno virtual
#   En Linux / Mac:
source .venv/bin/activate
#   En Windows:
.venv\Scripts\activate

# 4. Instalar dependencias (incluye solid-ws-core)
pip install -r requirements.txt

# 5. Iniciar el servidor
uvicorn api.main:app --reload --host 0.0.0.0 --port 8002
```

El servidor queda corriendo en `http://localhost:8002`.

### Frontend (Vite / vanilla JS)

```bash
# 1. Ir a la carpeta front
cd front

# 2. Instalar dependencias (solo la primera vez)
npm install

# 3. Iniciar servidor de desarrollo
npm run dev
```

El front queda corriendo en `http://localhost:5173`.

---

## Cómo probar que funciona

### 1. Health check

```bash
curl http://localhost:8000/health
```

Respuesta esperada: `{"status": "healthy"}`

### 2. Probar WebSocket con un script de prueba

Crea un archivo `test_ws.py`:

```python
import asyncio
import json
import sys

# Si no tienes websockets instalado:
# pip install websockets

async def test():
    # Conéctate al WebSocket de tu proyecto
    # Cambia la URL y el token según tu proyecto
    uri = "ws://localhost:8000/ws/plantillas?token=TOKEN_AQUI"

    try:
        from websockets import connect
        async with connect(uri) as ws:
            print("Conectado al WebSocket")

            # Enviar un mensaje
            await ws.send(json.dumps({"type": "LIST_SYNC"}))
            print("Mensaje enviado: LIST_SYNC")

            # Esperar respuesta
            respuesta = await ws.recv()
            print("Respuesta recibida:", respuesta[:200], "...")
    except ImportError:
        print("Necesitas instalar websockets: pip install websockets")
    except Exception as e:
        print("Error:", e)

asyncio.run(test())
```

Ejecutar:
```bash
python test_ws.py
```

### 3. Probar con herramienta gráfica (recomendado para no-programadores)

1. Abre tu navegador Chrome
2. Instala la extensión **"WebSocket King"** o **"Simple WebSocket Client"**
3. Conéctate a: `ws://localhost:8000/ws/plantillas?token=TU_TOKEN`
4. Envía mensajes como:
   ```json
   {"type": "LIST_SYNC"}
   ```
5. Observa las respuestas en vivo

---

## Cómo aplicar a diferentes escenarios

El core solo necesita 3 cosas para funcionar:
- un **room** (sala, grupo de conexiones)
- un **transport** (la conexión WebSocket)
- un **mensaje JSON** (lo que quieras enviar)

### Escenario 1: Avance de carga de archivos

**Backend** — cuando un archivo se está subiendo:
```python
from solid_ws_core.manager import ConnectionManager

manager = ConnectionManager()

# Cuando un usuario inicia una carga:
transport = FastAPITransport(websocket)  # o tu adapter
await manager.connect("upload:archivo_123", transport)

# Mientras se procesa, envías el progreso:
await manager.broadcast("upload:archivo_123", {
    "type": "UPDATED",
    "file_id": "archivo_123",
    "progress": 45,     # 45%
    "status": "procesando"
})

# Al terminar:
await manager.broadcast("upload:archivo_123", {
    "type": "UPDATED",
    "file_id": "archivo_123",
    "progress": 100,
    "status": "completado"
})
```

**Frontend** — escucha el progreso:
```javascript
const ws = new WebSocket("ws://localhost:8000/ws/upload?token=...");
ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === "UPDATED") {
        document.getElementById("barra").style.width = msg.progress + "%";
    }
};
```

### Escenario 2: Notificaciones en vivo

**Backend** — cuando ocurre un evento importante:
```python
await manager.send_to_user("user_456", {
    "type": "UPDATED",
    "title": "Nuevo mensaje",
    "body": "Tu archivo ha sido aprobado",
    "timestamp": "2026-05-23T10:30:00"
})
```

**Frontend** — muestra una notificación:
```javascript
ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === "UPDATED") {
        alert(msg.title + ": " + msg.body);
    }
};
```

### Escenario 3: Dashboard en tiempo real

**Backend** — envía métricas cada N segundos:
```python
import asyncio

async def emitir_metricas():
    while True:
        await manager.broadcast("dashboard", {
            "type": "UPDATED",
            "usuarios_activos": 42,
            "archivos_procesados": 1503,
            "errores_hoy": 2
        })
        await asyncio.sleep(5)  # cada 5 segundos
```

**Frontend** — actualiza el dashboard sin recargar:
```javascript
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    document.getElementById("usuarios").innerText = data.usuarios_activos;
    document.getElementById("archivos").innerText = data.archivos_procesados;
};
```

### Escenario 4: Chat por sala

**Backend**:
```python
await manager.broadcast("sala:proyecto_x", {
    "type": "UPDATED",
    "usuario": "Juan",
    "mensaje": "Hola a todos",
    "hora": "10:35"
})
```

**Frontend**:
```javascript
ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    const div = document.getElementById("chat");
    div.innerHTML += `<p><b>${msg.usuario}:</b> ${msg.mensaje}</p>`;
};
```

### Escenario 5: Bloqueo de archivos (el caso original)

```python
# Cuando alguien bloquea:
await manager.broadcast("plantillas", {
    "type": "LOCKED",
    "resource_id": 1,
    "locked_by": "usuario123"
})

# Cuando alguien desbloquea:
await manager.broadcast("plantillas", {
    "type": "UNLOCKED",
    "resource_id": 1,
    "locked_by": "usuario123"
})
```

---

## Tipos de evento disponibles en el core

| Nombre      | Significado                         |
|-------------|-------------------------------------|
| `LOCKED`    | Recurso bloqueado                   |
| `UNLOCKED`  | Recurso desbloqueado                |
| `UPDATED`   | Recurso actualizado / progreso      |
| `SYNC`      | Sincronización de datos             |
| `HEARTBEAT` | Latido para mantener conexión viva  |
| `ERROR`     | Error ocurrido                      |

Puedes usar estos o inventar los tuyos propios — el core no los valida.

---

## Resumen de la arquitectura

```
solid-ws-core (cero dependencias)
│
├── WebSocketTransport → Protocol (contrato que cualquier framework implementa)
├── ConnectionManager  → maneja salas, usuarios y broadcasts
├── EventType          → enum con tipos de evento genéricos
└── WSSettings         → configuración (dataclass, sin dependencias)

Tu proyecto
│
├── adapter (ej. FastAPITransport) → convierte WebSocket del framework al Transport
├── tus eventos de dominio         → ej. PlantillaEventType
└── tu lógica de negocio           → qué hacer cuando llega un mensaje
```

Cada proyecto implementa su propio **adapter** (solo 4 métodos: `accept`,
`send_json`, `receive_json`, `close`). El core no necesita saber qué
framework usas.
