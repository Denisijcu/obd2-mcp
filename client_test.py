#!/usr/bin/env python3
"""
Cliente de prueba para obd2-mcp. No necesita LM Studio ni hardware.

Levanta server.py como subproceso, hace el handshake MCP y llama las
herramientas una por una, manteniendo stdin abierto entre llamadas.

Uso:
    python client_test.py
    python client_test.py --real     # sin modo simulado (necesita adaptador)
"""

import json
import subprocess
import sys

MOCK = "--real" not in sys.argv

args = [sys.executable, "server.py"]
if MOCK:
    args.append("--mock")

proc = subprocess.Popen(
    args,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.DEVNULL,   # cámbialo a None para ver los logs del servidor
    text=True,
    bufsize=1,
    encoding="utf-8",
)


def send(payload: dict) -> None:
    proc.stdin.write(json.dumps(payload) + "\n")
    proc.stdin.flush()


def read() -> dict:
    line = proc.stdout.readline()
    if not line:
        raise RuntimeError("El servidor cerró la conexión inesperadamente.")
    return json.loads(line)


def call_tool(req_id: int, name: str, arguments: dict) -> None:
    send({
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    })
    response = read()

    if "error" in response:
        print(f"  ERROR: {response['error']}")
        return

    for block in response["result"]["content"]:
        print(block["text"])


def main() -> None:
    print(f"=== Iniciando servidor (mock={MOCK}) ===\n")

    # 1. Handshake
    send({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "client_test", "version": "1.0"},
        },
    })
    info = read()["result"]["serverInfo"]
    print(f"Conectado a: {info['name']} v{info['version']}\n")

    send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    # 2. Listar herramientas
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = read()["result"]["tools"]
    print(f"Herramientas disponibles ({len(tools)}):")
    for tool in tools:
        first_line = tool["description"].strip().split("\n")[0]
        print(f"  - {tool['name']}: {first_line}")

    # 3. Llamar cada herramienta
    pruebas = [
        ("read_dtc", {}),
        ("get_live_data", {}),
        ("explain_dtc", {"code": "p0420"}),   # minúscula: prueba la normalización
        ("explain_dtc", {"code": "P9999"}),   # no catalogado: prueba el decodificador
        ("explain_dtc", {"code": "ZZZZZ"}),   # inválido: prueba el manejo de errores
    ]

    for i, (name, arguments) in enumerate(pruebas, start=3):
        print(f"\n{'=' * 60}\n{name}({arguments})\n{'=' * 60}")
        call_tool(i, name, arguments)

    print("\n=== Todas las pruebas completadas ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nFallo: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        proc.stdin.close()
        proc.wait(timeout=5)