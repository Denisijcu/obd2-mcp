#!/usr/bin/env python3
"""
obd2-mcp — Servidor MCP para diagnóstico OBD-II.

Uso:
    python obd2_mcp.py                 # conecta al adaptador real
    python obd2_mcp.py --mock          # datos simulados, sin hardware
    OBD_MOCK=1 python obd2_mcp.py      # igual, vía variable de entorno

Requisitos:
    pip install "mcp[cli]>=2" obd
"""

import os
import random
import sys
from typing import Any, Optional

# mcp >= 2.0.0 (v1 era: from mcp.server.fastmcp import FastMCP)
from mcp.server.fastmcp import FastMCP

MOCK = "--mock" in sys.argv or os.getenv("OBD_MOCK") == "1"

mcp = FastMCP("obd2-mcp")

_conn: Optional[Any] = None


def log(msg: str) -> None:
    """Todo el logging va a stderr. stdout es SOLO protocolo MCP."""
    print(msg, file=sys.stderr, flush=True)


def get_conn():
    """Conexión perezosa y cacheada. No se conecta al arrancar el proceso:
    el escaneo de puertos serie tarda 10-20s y el host haría timeout."""
    global _conn
    if MOCK:
        return None
    if _conn is None:
        import obd  # import perezoso: si falta pyserial no tumba el arranque
        log("[INFO] Conectando al adaptador OBD...")
        _conn = obd.OBD()
        if not _conn.is_connected():
            log("[WARN] Adaptador no detectado.")
    return _conn


def unwrap(value: Any) -> Any:
    """python-OBD devuelve Pint Quantity, que no es JSON-serializable."""
    if value is None:
        return None
    magnitude = getattr(value, "magnitude", None)
    if magnitude is not None:
        return round(float(magnitude), 2)
    return value


DTC_DB = {
    "P0420": "Eficiencia del catalizador por debajo del umbral (banco 1).",
    "P0171": {
        "desc": "Sistema demasiado pobre (banco 1).",
        "meaning": "Exceso de aire respecto al combustible; la ECU no logra compensar.",
        "causas": ["Fuga de vacío", "MAF sucio o fallando",
                   "Filtro de combustible obstruido", "Bomba de combustible débil",
                   "Inyectores sucios", "Fuga en el escape antes del sensor O2"],
        "severidad": "media",
        "sintomas": ["Ralentí inestable", "Pérdida de potencia", "Consumo elevado"],
    },
    "P0174": "Sistema demasiado pobre (banco 2).",
    "P0300": "Fallo de encendido aleatorio en múltiples cilindros.",
    "P0301": "Fallo de encendido en cilindro 1.",
    "P0302": "Fallo de encendido en cilindro 2.",
    "P0303": "Fallo de encendido en cilindro 3.",
    "P0304": "Fallo de encendido en cilindro 4.",
    "P0442": "Fuga pequeña en el sistema EVAP.",
    "P0455": "Fuga grande en el sistema EVAP.",
    "P0500": "Fallo en el sensor de velocidad del vehículo.",
    "P0601": "Error de checksum en la memoria interna de la ECU.",
    "B1310": "Fallo en el módulo de control de carrocería (BCM).",
}


@mcp.tool()
def read_dtc() -> dict:
    """Lee los códigos de fallo (DTC) almacenados en la ECU del vehículo."""
    if MOCK:
        codes = ["P0420", "P0171"]
        return {
            "status": "success",
            "mode": "mock",
            "dtc_count": len(codes),
            "dtc_codes": codes,
            "details": [{"code": c, "description": DTC_DB.get(c, "Desconocido")} for c in codes],
        }

    import obd

    conn = get_conn()
    if conn is None or not conn.is_connected():
        return {"status": "error", "message": "Sin conexión al OBD. Usa --mock o revisa el adaptador."}

    response = conn.query(obd.commands.GET_DTC)
    raw = response.value or []
    # GET_DTC devuelve tuplas (codigo, descripcion)
    details = [
        {"code": item[0], "description": item[1] or DTC_DB.get(item[0], "Sin descripción")}
        if isinstance(item, (tuple, list)) else {"code": str(item), "description": DTC_DB.get(str(item), "Sin descripción")}
        for item in raw
    ]
    return {
        "status": "success",
        "mode": "live",
        "dtc_count": len(details),
        "dtc_codes": [d["code"] for d in details],
        "details": details,
        "message": "Sin códigos de fallo" if not details else f"Se encontraron {len(details)} códigos",
    }


@mcp.tool()
def get_live_data() -> dict:
    """Lee datos en tiempo real: RPM, velocidad, temperatura del refrigerante y carga del motor."""
    if MOCK:
        return {
            "status": "success",
            "mode": "mock",
            "rpm": random.randint(750, 3200),
            "speed_kmh": random.randint(0, 120),
            "coolant_temp_c": random.randint(82, 96),
            "engine_load_percent": round(random.uniform(12.0, 68.0), 1),
        }

    import obd

    conn = get_conn()
    if conn is None or not conn.is_connected():
        return {"status": "error", "message": "Sin conexión al OBD. Usa --mock o revisa el adaptador."}

    readings = {
        "rpm": obd.commands.RPM,
        "speed_kmh": obd.commands.SPEED,
        "coolant_temp_c": obd.commands.COOLANT_TEMP,
        "engine_load_percent": obd.commands.ENGINE_LOAD,
    }
    result = {"status": "success", "mode": "live"}
    for key, command in readings.items():
        try:
            result[key] = unwrap(conn.query(command).value)
        except Exception as exc:
            log(f"[WARN] Fallo leyendo {key}: {exc}")
            result[key] = None
    return result


@mcp.tool()
def explain_dtc(code: str) -> dict:
    """Explica el significado de un código de fallo OBD-II específico.

    Args:
        code: Código DTC, por ejemplo "P0420".
    """
    normalized = (code or "").upper().strip()
    if not normalized:
        return {"status": "error", "message": "Falta el parámetro 'code'."}

    description = DTC_DB.get(normalized)
    return {
        "status": "success",
        "code": normalized,
        "description": description or "Código no encontrado en la base de datos local.",
        "known": description is not None,
        "advice": "Consulta el manual del vehículo o un mecánico para un diagnóstico preciso.",
    }


if __name__ == "__main__":
    log(f"[INFO] obd2-mcp iniciando (mock={MOCK})")
    mcp.run(transport="stdio")