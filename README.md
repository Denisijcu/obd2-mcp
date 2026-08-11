# obd2-mcp

Servidor **MCP (Model Context Protocol)** que conecta un LLM local con la computadora de tu carro a través de un adaptador OBD-II.

En vez de leer códigos de fallo crudos en una app y buscarlos en Google, le preguntas al modelo *"¿qué tiene el carro?"* y él llama las herramientas, lee la ECU y te razona el diagnóstico.

```
Tú ──▶ LM Studio (gemma-4-12b-qat) ──▶ obd2-mcp ──▶ ELM327 ──▶ ECU del carro
```

Probado localmente con **LM Studio 0.4.20** y **google/gemma-4-12b-qat**, sin enviar un solo byte a la nube.

---

## Qué hace

El servidor expone tres herramientas al modelo:

| Herramienta | Qué hace |
|---|---|
| `read_dtc` | Lee los códigos de fallo (DTC) almacenados en la ECU |
| `get_live_data` | Lee RPM, velocidad, temperatura del refrigerante y carga del motor |
| `explain_dtc` | Explica un código concreto: significado, causas, síntomas y severidad |

Todo viene acompañado de una base de datos local de **55 códigos DTC** con causas probables, síntomas y notas de diagnóstico. Los códigos que no están catalogados no devuelven "no encontrado": un decodificador estructural interpreta la letra y los dígitos para dar contexto útil de todas formas.

---

## Ejemplo real

**Pregunta:** *"Lee los códigos y dime cuál arreglo primero"*

**Respuesta del modelo** (tras llamar `read_dtc`):

> Deberías arreglar primero el **P0171 (Sistema demasiado pobre)**.
>
> 1. **Es la causa raíz:** cuando un motor funciona pobre, la temperatura en la cámara de combustión sube mucho.
> 2. **Protege el catalizador:** esa alta temperatura es la que suele dañar el convertidor catalítico, provocando el P0420.
> 3. **Ahorro de dinero:** si cambias el catalizador sin arreglar el P0171, podrías dañar el nuevo rápidamente.

El modelo pone el razonamiento; el servidor pone los datos verificados. Esa división es justamente la gracia del MCP: la herramienta no alucina porque solo reporta, y el modelo razona sobre hechos en lugar de recuerdos difusos.

---

## Requisitos

- **Python 3.10+**
- **`mcp` 1.x** — ver la advertencia de versiones abajo, es importante
- **`obd`** (python-OBD) para hablar con el adaptador
- Un adaptador **ELM327** (USB o Bluetooth SPP) — opcional, hay modo simulado
- Un host MCP: **LM Studio**, Claude Desktop o cualquiera que soporte el protocolo

---

## ⚠️ Advertencia de versiones: `mcp` 1.x vs 2.x

El SDK de Python de MCP publicó la **versión 2.0.0 el 28 de julio de 2026** con cambios que rompen todo:

- `FastMCP` se renombró a `MCPServer`
- El módulo `mcp.server.fastmcp` **se eliminó**, no se deprecó → ahora es `mcp.server.mcpserver`
- Los tipos del protocolo se movieron al paquete `mcp-types`

Si tu `pyproject.toml` declara `mcp` sin tope superior, pip te instala la 2.0.0 y el proyecto revienta con:

```
ModuleNotFoundError: No module named 'mcp.server.fastmcp'
```

**Este proyecto usa la API v1.** Fija la versión:

```toml
dependencies = ["mcp[cli]>=1.10,<2", "obd"]
```

La línea 1.x sigue recibiendo parches de seguridad y bugs críticos, así que no hay urgencia de migrar. Si quieres portarlo a v2, son dos líneas: el import y el constructor (`MCPServer` acepta los mismos decoradores `@mcp.tool()`).

---

## Instalación

```bash
git clone https://github.com/Denisijcu/obd2-mcp.git
cd obd2-mcp

python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

pip install "mcp[cli]>=1.10,<2" obd
```

Verifica que el import correcto resuelve:

```bash
python -c "from mcp.server.fastmcp import FastMCP; print('OK')"
```

---

## Estructura

```
obd2-mcp/
├── server.py         # Servidor MCP: define las tres herramientas
├── dtc_db.py         # Base de datos de códigos + decodificador estructural
├── client_test.py    # Cliente de prueba (no necesita LM Studio)
└── README.md
```

---

## Modo simulado (sin hardware)

Para desarrollar sin tener el carro delante:

```bash
python server.py --mock
# o con variable de entorno:
OBD_MOCK=1 python server.py
```

En modo simulado `read_dtc` devuelve siempre **P0420 y P0171** fijos, y `get_live_data` genera valores aleatorios dentro de rangos realistas.

> **Truco:** como los códigos del mock son fijos, tienes un detector de alucinaciones gratis. Si el modelo te reporta códigos distintos a P0420/P0171, se los inventó y no llamó la herramienta.

---

## Probar el servidor

Cuando arrancas el servidor directo, **se queda colgado sin imprimir nada más**. Eso es correcto: está esperando mensajes JSON-RPC por stdin. `Ctrl+C` para salir.

Para probarlo de verdad, usa el cliente incluido:

```bash
python client_test.py
```

Debe imprimir el handshake y luego la salida de las cuatro llamadas de prueba.

> **No uses `Get-Content probe.jsonl | python server.py`.** Al terminar el archivo, stdin llega a EOF, el servidor empieza a cerrar y pierde las respuestas que todavía no había escrito. Vas a ver menos respuestas de las que pediste y parecerá un bug del servidor cuando no lo es. El cliente de prueba mantiene stdin abierto y lee respuesta por respuesta.

---

## Configurar LM Studio

Edita el `mcp.json` de LM Studio (pestaña **Integrations** → **Install** → editar `mcp.json`):

```json
{
  "mcpServers": {
    "obd": {
      "command": "C:\\ruta\\a\\obd2-mcp\\venv\\Scripts\\python.exe",
      "args": ["C:\\ruta\\a\\obd2-mcp\\server.py"],
      "env": { "OBD_MOCK": "1" }
    }
  }
}
```

Puntos críticos:

- **Usa la ruta absoluta al Python del venv.** Si pones `python` a secas, LM Studio levanta el intérprete del sistema, que no tiene `mcp` instalado.
- **Doble backslash** en las rutas de Windows.
- **Nunca imprimas a stdout** en tu código. stdout es exclusivo del protocolo JSON-RPC; cualquier `print()` corrompe la sesión. Por eso todo el logging del proyecto va a `stderr`.

Si todo va bien, verás `mcp/obd` en Integrations con las tres herramientas listadas.

### Ajustes recomendados del modelo

Probado con `google/gemma-4-12b-qat`:

| Ajuste | Valor | Por qué |
|---|---|---|
| Context Length | 16384 | Más es desperdicio: con tres herramientas no pasas de 4k. Un contexto enorme infla el KV cache y te come VRAM |
| Evaluation Batch Size | 512 | Valores altos consumen VRAM sin beneficio real en chat |
| GPU Offload | máximo que aguante tu VRAM | |
| Limit Response Length | desactivado o ≥4096 | **Si está bajo, las respuestas largas se cortan a media frase** |

El modo **Think** añade 30-60 segundos por respuesta y aporta poco en diagnóstico OBD. Pruébalo apagado.

---

## Preguntas para probar

**Directas** (una sola herramienta):
- *"Usa read_dtc y dime qué códigos hay"*
- *"¿A cuántas RPM está el motor?"*
- *"¿Qué significa el código P0420?"*

**El modelo elige la herramienta:**
- *"¿Tiene el carro algún fallo?"*
- *"Dame un diagnóstico rápido"*

**Encadenadas** (la prueba de fuego):
- *"Lee los códigos y explícame cada uno"*
- *"¿Cuál de estos fallos arreglo primero?"*
- *"¿Estos códigos están relacionados entre sí?"*

**Casos límite:**
- *"¿Qué significa el código ZZZZ?"* → debe devolver `known: false`, no inventar
- *"¿Qué significa p0300?"* en minúscula → prueba la normalización

---

## Base de datos DTC

`dtc_db.py` cubre 55 códigos con este esquema uniforme:

```python
{
  "code": "P0171",
  "known": True,
  "desc": "Sistema demasiado pobre (banco 1).",
  "meaning": "Entra más aire del que la ECU puede compensar con combustible...",
  "causas": ["Fuga de vacío", "MAF sucio o descalibrado", ...],
  "severidad": "media",          # baja | media | alta | critica
  "sintomas": ["Ralentí inestable", "Pérdida de potencia", ...],
  "nota": "Confírmalo con los fuel trims..."
}
```

`lookup_dtc()` **siempre** devuelve la misma forma, esté el código en la base o no. Eso evita que el modelo reciba estructuras inesperadas.

Para códigos no catalogados, el decodificador estructural interpreta la nomenclatura SAE:

- **Primera letra:** P (tren motriz), B (carrocería), C (chasis), U (red/comunicación)
- **Segundo dígito:** 0 = genérico SAE, 1 = específico del fabricante
- **Tercer dígito:** subsistema (combustible/aire, encendido, emisiones, transmisión...)

Así `P9999` no devuelve "no encontrado" sino *"tren motriz, subsistema transmisión"*.

### Añadir códigos

```python
"P0128": _e(
    "Termostato por debajo de la temperatura de regulación.",
    "El motor nunca alcanza su temperatura normal de trabajo.",
    ["Termostato pegado abierto", "Sensor ECT fuera de calibración"],
    "baja",
    ["Aguja de temperatura baja", "Calefacción tibia", "Consumo elevado"],
    "El termostato es barato y suele resolverlo.",   # nota opcional
),
```

La `severidad` debe ser una de las cuatro válidas. Corre `python dtc_db.py` para validar el esquema.

---

## Conectar el hardware

### Windows + Bluetooth

1. Enciende el carro con la llave en **ON** (no hace falta arrancar el motor — sin ignición la ECU no responde)
2. Empareja el adaptador por Bluetooth
3. **Configuración → Bluetooth → Más opciones de Bluetooth → pestaña Puertos COM**
4. Anota el puerto **saliente** (el adaptador crea dos; el entrante no sirve)

Si no aparece ningún COM pero el dispositivo sí está emparejado, tu adaptador es **BLE (Bluetooth Low Energy)**, no SPP clásico. `python-OBD` habla por puerto serie y no puede usarlo directamente — necesitarías un puente con `bleak`. Los adaptadores compatibles con iPhone suelen ser BLE.

### Configuración de la conexión

Quita `--mock` y ajusta en `server.py`:

```python
_conn = obd.OBD(
    portstr="COM5",      # tu puerto saliente
    baudrate=38400,      # 38400 o 9600 en clones; 115200 en OBDLink
    protocol="6",        # ISO 15765-4 CAN 11-bit/500kbps
    fast=False,          # desactiva optimizaciones que los clones no soportan
    timeout=30,
)
```

`protocol="6"` funciona en prácticamente cualquier vehículo de 2008 en adelante.

### Descubrir qué soporta tu ECU

```python
import obd
conn = obd.OBD(portstr="COM5", protocol="6", fast=False)
for cmd in conn.supported_commands:
    print(cmd.name, "-", cmd.desc)
```

No crees herramientas para PIDs que tu ECU no soporta: devuelven `None` y el modelo alucina sobre datos vacíos.

---

## Solución de problemas

| Síntoma | Causa |
|---|---|
| `No module named 'mcp.server.fastmcp'` | Tienes `mcp` 2.x instalado. Fija `<2` |
| `No module named 'mcp.server.mcpserver'` | Al revés: tienes 1.x y código de v2 |
| `pip show` dice 2.0.0 pero el árbol es de v1 | Instalación mixta. `pip uninstall -y mcp mcp-types` y reinstala, o crea un venv limpio |
| El plugin no carga en LM Studio | Ruta al Python del venv equivocada, o algún `print()` a stdout |
| `no ports found` | Adaptador sin emparejar, o es BLE en vez de SPP |
| Conecta pero todo devuelve `None` | Llave sin poner en ON, o protocolo mal negociado (fuerza `protocol="6"`) |
| La respuesta se corta a media frase | **Limit Response Length** activado bajo en LM Studio |
| Warning de `pydantic_settings` sobre `lifespan` | Ruido interno del SDK, va a stderr, ignóralo |

---

## Limitaciones conocidas

- **Solo PIDs genéricos OBD-II.** Motor y emisiones. ABS, airbag, transmisión y TPMS viven en PIDs propietarios (modo 0x22, UDS) que un ELM327 estándar no expone.
- **55 códigos catalogados**, no los 5000+ genéricos que existen. Los propietarios de cada marca (P1xxx) tampoco están.
- **Solo lectura.** No borra códigos ni hace pruebas de actuadores, a propósito.
- `python-OBD` bloquea durante las consultas; la conexión es perezosa para no colgar el handshake MCP.

---

## Roadmap

- [ ] Parámetro `detalle: bool` en `read_dtc` para respuestas compactas (ahorra ~160 tokens por código)
- [ ] Herramienta `diagnose_fuel_system`: cruza fuel trims + MAF para confirmar o descartar fugas de vacío
- [ ] Puente BLE con `bleak` para adaptadores que no exponen puerto COM
- [ ] Más códigos en la base, especialmente propietarios de Toyota
- [ ] Lectura de freeze frame (condiciones del motor en el momento del fallo)

---

## Seguridad

Este proyecto **solo lee**. No borra códigos, no escribe en la ECU y no ejecuta pruebas de actuadores.

Un diagnóstico generado por un LLM es un punto de partida, no un veredicto. Antes de gastar dinero en piezas, confirma con un mecánico. Y si la luz de check **parpadea**, apaga el motor: estás mandando gasolina cruda al catalizador.

---

## Licencia

MIT

---

*Construido en Miami con Python, café y un Toyota C-HR 2019 que tiene sus mañas.*