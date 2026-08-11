"""
Base de datos de códigos DTC (OBD-II) con decodificador estructural.

Uso:
    from dtc_db import lookup_dtc
    info = lookup_dtc("P0171")   # dict normalizado, siempre con 'known'
"""

from typing import Any

SEV = ("baja", "media", "alta", "critica")


def _e(desc, meaning, causas, severidad, sintomas, nota=None):
    d = {
        "desc": desc,
        "meaning": meaning,
        "causas": causas,
        "severidad": severidad,
        "sintomas": sintomas,
    }
    if nota:
        d["nota"] = nota
    return d


DTC_DB: dict[str, dict[str, Any]] = {
    # ---------------- Medición de aire / combustible (P01xx) ----------------
    "P0011": _e(
        "Posición del árbol de levas de admisión sobre-avanzada (banco 1).",
        "El sistema VVT-i no logra mantener la sincronización comandada por la ECU.",
        ["Aceite sucio o de viscosidad incorrecta", "Filtro del actuador OCV obstruido",
         "Válvula de control de aceite (OCV) fallando", "Cadena de distribución estirada"],
        "media",
        ["Ralentí inestable", "Pérdida de potencia a bajas RPM", "Consumo elevado"],
        "Muy común en Toyota. Empieza por un cambio de aceite y limpieza de la OCV antes de sospechar mecánica.",
    ),
    "P0014": _e(
        "Posición del árbol de levas de escape sobre-avanzada (banco 1).",
        "Igual que P0011 pero en el árbol de escape.",
        ["Aceite degradado", "OCV de escape sucia o fallando", "Sensor de posición de leva sucio"],
        "media",
        ["Ralentí irregular", "Tirones en aceleración"],
    ),
    "P0016": _e(
        "Correlación cigüeñal / árbol de levas incorrecta (banco 1, sensor A).",
        "Las señales de posición de cigüeñal y leva no coinciden; la ECU no puede sincronizar la inyección.",
        ["Cadena o correa de distribución saltada", "Tensor de cadena desgastado",
         "Sensor de posición de leva o cigüeñal fallando", "Engranaje VVT dañado"],
        "alta",
        ["Arranque difícil o imposible", "Ruido de cadena", "Motor sin fuerza"],
        "No sigas manejando: una cadena saltada puede doblar válvulas.",
    ),
    "P0100": _e(
        "Circuito del sensor de flujo de masa de aire (MAF) — mal funcionamiento.",
        "La ECU no recibe una señal válida del MAF y no puede calcular la carga del motor.",
        ["MAF desconectado o sucio", "Cableado cortado o en corto", "Fusible del circuito"],
        "media",
        ["Motor en modo de emergencia", "Aceleración pobre", "Consumo alto"],
    ),
    "P0101": _e(
        "Rango/rendimiento del sensor MAF fuera de lo esperado.",
        "El MAF responde, pero sus lecturas no cuadran con las RPM y la posición del acelerador.",
        ["MAF sucio (polvo o aceite del filtro)", "Fuga de aire después del MAF",
         "Filtro de aire tapado", "Manguera de admisión rota"],
        "media",
        ["Ralentí inestable", "Vacilación al acelerar", "Consumo elevado"],
        "Límpialo con spray específico para MAF; nunca con desengrasante ni con el dedo.",
    ),
    "P0102": _e(
        "Señal del MAF demasiado baja.",
        "Voltaje del sensor por debajo del rango operativo.",
        ["MAF sucio o dañado", "Conector flojo", "Fuga de aire grande antes del cuerpo de aceleración"],
        "media",
        ["Poca potencia", "Ahogo al acelerar"],
    ),
    "P0103": _e(
        "Señal del MAF demasiado alta.",
        "Voltaje del sensor por encima del rango operativo.",
        ["MAF dañado", "Cortocircuito en el cableado", "Filtro de aire ausente"],
        "media",
        ["Mezcla rica", "Humo negro", "Consumo elevado"],
    ),
    "P0106": _e(
        "Rango/rendimiento del sensor MAP incorrecto.",
        "La presión absoluta del múltiple no concuerda con las condiciones del motor.",
        ["Manguera de vacío del MAP rota o desconectada", "Sensor MAP sucio", "Fuga de vacío"],
        "media",
        ["Ralentí inestable", "Consumo elevado"],
    ),
    "P0113": _e(
        "Señal del sensor de temperatura del aire de admisión (IAT) demasiado alta.",
        "La ECU lee una resistencia excesiva, como si el aire estuviera extremadamente frío.",
        ["Sensor IAT dañado", "Circuito abierto", "Conector corroído"],
        "baja",
        ["Arranque en frío difícil", "Ligero aumento de consumo"],
    ),
    "P0116": _e(
        "Rango/rendimiento del sensor de temperatura del refrigerante (ECT).",
        "La lectura de temperatura no evoluciona como debería durante el calentamiento.",
        ["Sensor ECT fallando", "Termostato pegado abierto", "Nivel bajo de refrigerante"],
        "media",
        ["Ventilador siempre encendido", "Calefacción tibia", "Consumo elevado"],
    ),
    "P0118": _e(
        "Señal del sensor ECT demasiado alta.",
        "Circuito abierto: la ECU interpreta un motor congelado y enriquece la mezcla.",
        ["Sensor ECT dañado", "Cable cortado", "Conector suelto"],
        "media",
        ["Consumo muy alto", "Humo negro", "Ventilador a máxima velocidad"],
    ),
    "P0121": _e(
        "Rango/rendimiento del sensor de posición del acelerador (TPS).",
        "La señal del TPS no coincide con lo que reportan el MAF y el pedal.",
        ["TPS desgastado", "Cuerpo de aceleración sucio", "Cableado dañado"],
        "media",
        ["Aceleración errática", "Cambios bruscos", "Modo de emergencia"],
    ),
    "P0125": _e(
        "Temperatura insuficiente de refrigerante para entrar en lazo cerrado.",
        "El motor tarda demasiado en calentarse y la ECU se queda en lazo abierto, inyectando de más.",
        ["Termostato pegado abierto", "Sensor ECT lento", "Nivel bajo de refrigerante"],
        "baja",
        ["Consumo elevado en trayectos cortos", "Calefacción débil"],
    ),
    "P0128": _e(
        "Termostato del refrigerante por debajo de la temperatura de regulación.",
        "El motor nunca alcanza su temperatura normal de trabajo.",
        ["Termostato pegado abierto (causa más común)", "Sensor ECT fuera de calibración"],
        "baja",
        ["Aguja de temperatura baja", "Calefacción tibia", "Consumo elevado"],
        "El termostato es barato y suele resolverlo. No lo dejes: el desgaste del motor aumenta en frío.",
    ),
    "P0130": _e(
        "Circuito del sensor de oxígeno (banco 1, sensor 1).",
        "La señal del sensor O2 delantero es inválida o no cambia.",
        ["Sensor O2 agotado", "Cableado o conector dañado", "Fuga de escape antes del sensor"],
        "media",
        ["Consumo elevado", "Fallo de emisiones"],
    ),
    "P0134": _e(
        "Sin actividad detectada en el sensor de oxígeno (banco 1, sensor 1).",
        "El sensor no genera señal: normalmente está muerto o sin calentar.",
        ["Sensor O2 fallecido", "Calefactor del sensor sin alimentación", "Fusible quemado"],
        "media",
        ["Consumo elevado", "Ralentí irregular"],
    ),
    "P0135": _e(
        "Circuito del calefactor del sensor de oxígeno (banco 1, sensor 1).",
        "El elemento calefactor del sensor no alcanza temperatura operativa.",
        ["Calefactor interno quemado", "Fusible o relé", "Cableado en corto"],
        "media",
        ["Luz de check encendida", "Consumo algo elevado en frío"],
    ),
    "P0138": _e(
        "Voltaje alto en el sensor de oxígeno (banco 1, sensor 2).",
        "El sensor posterior al catalizador reporta mezcla rica de forma constante.",
        ["Sensor O2 trasero contaminado", "Fuga de combustible al escape", "Cortocircuito en señal"],
        "media",
        ["Olor a gasolina en el escape", "Consumo elevado"],
    ),
    "P0171": _e(
        "Sistema demasiado pobre (banco 1).",
        "Entra más aire del que la ECU puede compensar con combustible; los trims se van muy positivos.",
        ["Fuga de vacío (mangueras, junta de admisión, PCV)", "MAF sucio o descalibrado",
         "Filtro de combustible obstruido", "Bomba de combustible débil",
         "Inyectores sucios", "Fuga de escape antes del sensor O2"],
        "media",
        ["Ralentí inestable", "Pérdida de potencia", "Consumo elevado", "Tirones en aceleración"],
        "Confírmalo con los fuel trims: LONG_FUEL_TRIM_1 por encima de +10% apunta a fuga de vacío.",
    ),
    "P0172": _e(
        "Sistema demasiado rico (banco 1).",
        "Entra más combustible del necesario; los trims se van negativos para compensar.",
        ["MAF sobreestimando el flujo", "Regulador de presión de combustible fallando",
         "Inyector goteando", "Sensor ECT reportando motor frío", "Filtro de aire tapado"],
        "media",
        ["Humo negro", "Olor fuerte a gasolina", "Consumo muy elevado", "Bujías carbonizadas"],
    ),
    "P0174": _e(
        "Sistema demasiado pobre (banco 2).",
        "Igual que P0171 pero en el segundo banco de cilindros.",
        ["Fuga de vacío", "MAF sucio", "Presión de combustible baja", "Inyectores sucios"],
        "media",
        ["Ralentí inestable", "Pérdida de potencia", "Consumo elevado"],
        "En motores de 4 cilindros en línea no existe banco 2; si aparece, sospecha de la ECU o del escáner.",
    ),
    "P0175": _e(
        "Sistema demasiado rico (banco 2).",
        "Exceso de combustible en el segundo banco.",
        ["Inyector goteando", "Presión de combustible alta", "Sensor O2 falso"],
        "media",
        ["Humo negro", "Consumo muy elevado"],
    ),
    "P0201": _e(
        "Circuito del inyector — cilindro 1.",
        "La ECU detecta una anomalía eléctrica en el inyector del cilindro 1.",
        ["Inyector abierto o en corto", "Conector suelto", "Cableado dañado", "Driver de la ECU"],
        "alta",
        ["Fallo de encendido", "Vibración", "Pérdida notable de potencia"],
    ),
    "P0300": _e(
        "Fallo de encendido aleatorio en múltiples cilindros.",
        "La ECU detecta combustiones incompletas repartidas, sin un cilindro dominante.",
        ["Bujías gastadas", "Bobinas fallando", "Fuga de vacío grande",
         "Presión de combustible baja", "Compresión baja", "Distribución desfasada"],
        "alta",
        ["Vibración fuerte", "Check parpadeando", "Pérdida severa de potencia"],
        "Si la luz de check PARPADEA, apaga y no manejes: estás mandando gasolina cruda al catalizador.",
    ),
    "P0301": _e(
        "Fallo de encendido en cilindro 1.",
        "Combustión incompleta localizada en el cilindro 1.",
        ["Bujía o bobina del cilindro 1", "Inyector obstruido", "Compresión baja", "Válvula quemada"],
        "alta",
        ["Vibración", "Ralentí irregular", "Check parpadeando bajo carga"],
        "Truco: intercambia la bobina con otro cilindro. Si el código se mueve, era la bobina.",
    ),
    "P0302": _e(
        "Fallo de encendido en cilindro 2.",
        "Combustión incompleta localizada en el cilindro 2.",
        ["Bujía o bobina del cilindro 2", "Inyector obstruido", "Compresión baja"],
        "alta",
        ["Vibración", "Ralentí irregular"],
    ),
    "P0303": _e(
        "Fallo de encendido en cilindro 3.",
        "Combustión incompleta localizada en el cilindro 3.",
        ["Bujía o bobina del cilindro 3", "Inyector obstruido", "Compresión baja"],
        "alta",
        ["Vibración", "Ralentí irregular"],
    ),
    "P0304": _e(
        "Fallo de encendido en cilindro 4.",
        "Combustión incompleta localizada en el cilindro 4.",
        ["Bujía o bobina del cilindro 4", "Inyector obstruido", "Compresión baja"],
        "alta",
        ["Vibración", "Ralentí irregular"],
    ),
    "P0325": _e(
        "Circuito del sensor de detonación (knock) — banco 1.",
        "La ECU pierde la señal del sensor y retrasa el encendido por precaución.",
        ["Sensor de detonación dañado", "Cableado o conector", "Par de apriete incorrecto"],
        "media",
        ["Pérdida de potencia", "Consumo elevado", "Cascabeleo bajo carga"],
    ),
    "P0335": _e(
        "Circuito del sensor de posición del cigüeñal (CKP).",
        "Sin señal de cigüeñal la ECU no sabe cuándo inyectar ni chispear.",
        ["Sensor CKP fallando", "Rueda dentada dañada", "Cableado", "Limaduras en la punta del sensor"],
        "alta",
        ["Motor no arranca", "Se apaga en marcha", "Arranque intermitente"],
    ),
    "P0340": _e(
        "Circuito del sensor de posición del árbol de levas (CMP).",
        "La ECU pierde la referencia de fase y cae a inyección secuencial de respaldo.",
        ["Sensor CMP dañado", "Cableado", "Cadena de distribución saltada", "Engranaje VVT"],
        "alta",
        ["Arranque prolongado", "Pérdida de potencia", "Motor que se apaga"],
    ),
    "P0401": _e(
        "Flujo insuficiente del sistema EGR.",
        "La recirculación de gases de escape no alcanza el caudal esperado.",
        ["Válvula EGR obstruida por carbón", "Conductos EGR tapados",
         "Sensor de posición EGR", "Manguera de vacío rota"],
        "media",
        ["Cascabeleo bajo carga", "Fallo de emisiones", "Ralentí normal (síntoma sutil)"],
    ),
    "P0420": _e(
        "Eficiencia del catalizador por debajo del umbral (banco 1).",
        "Los sensores O2 delantero y trasero muestran señales demasiado parecidas: el catalizador ya no procesa los gases.",
        ["Catalizador degradado por edad o kilometraje",
         "Daño causado por mezcla pobre/rica prolongada (P0171/P0172)",
         "Fallo de encendido que mandó gasolina cruda al catalizador",
         "Sensor O2 trasero envejecido dando falso positivo",
         "Fuga de escape entre los dos sensores"],
        "media",
        ["Sin síntomas de manejo", "Fallo de emisiones", "A veces olor a azufre"],
        "Antes de gastar en catalizador, descarta el sensor O2 trasero y arregla cualquier código de mezcla o misfire.",
    ),
    "P0430": _e(
        "Eficiencia del catalizador por debajo del umbral (banco 2).",
        "Igual que P0420 en el segundo banco.",
        ["Catalizador degradado", "Sensor O2 trasero del banco 2", "Fuga de escape"],
        "media",
        ["Sin síntomas de manejo", "Fallo de emisiones"],
    ),
    "P0441": _e(
        "Flujo de purga incorrecto en el sistema EVAP.",
        "La válvula de purga del canister no está moviendo el vapor como espera la ECU.",
        ["Válvula de purga pegada", "Manguera de vacío rota", "Canister saturado"],
        "baja",
        ["Sin síntomas", "Ocasional olor a gasolina", "Fallo de emisiones"],
    ),
    "P0442": _e(
        "Fuga pequeña detectada en el sistema EVAP.",
        "El sistema no mantiene la presión: hay un escape pequeño de vapores de combustible.",
        ["Tapa de gasolina floja o con junta seca (causa #1)",
         "Manguera EVAP agrietada", "Válvula de purga con fuga", "Canister fisurado"],
        "baja",
        ["Sin síntomas de manejo", "Leve olor a gasolina", "Fallo de emisiones"],
        "Aprieta bien la tapa de gasolina y maneja unos días. Se resuelve solo más veces de las que crees.",
    ),
    "P0446": _e(
        "Circuito de control de ventilación del EVAP — mal funcionamiento.",
        "La válvula de venteo del canister no responde correctamente.",
        ["Válvula de venteo obstruida (polvo, insectos)", "Cableado", "Canister dañado"],
        "baja",
        ["Sin síntomas", "Dificultad al cargar gasolina"],
    ),
    "P0455": _e(
        "Fuga grande detectada en el sistema EVAP.",
        "Pérdida importante de estanqueidad en el circuito de vapores.",
        ["Tapa de gasolina ausente o mal puesta", "Manguera EVAP desconectada",
         "Cuello de llenado dañado", "Canister roto"],
        "baja",
        ["Olor a gasolina notable", "Fallo de emisiones"],
    ),
    "P0456": _e(
        "Fuga muy pequeña detectada en el sistema EVAP.",
        "Micro-fuga en el circuito de vapores, típicamente en juntas.",
        ["Junta de la tapa de gasolina reseca", "Micro-grieta en manguera", "Válvula de purga"],
        "baja",
        ["Sin síntomas", "Fallo de emisiones"],
    ),
    "P0500": _e(
        "Fallo en el sensor de velocidad del vehículo (VSS).",
        "La ECU no recibe una señal coherente de velocidad.",
        ["Sensor VSS dañado", "Cableado", "Sensor ABS de rueda (en vehículos que derivan de ahí)"],
        "media",
        ["Velocímetro errático", "Cambios bruscos", "Cruise control inoperante"],
    ),
    "P0505": _e(
        "Mal funcionamiento del sistema de control de ralentí.",
        "La ECU no logra mantener las RPM de ralentí en el rango objetivo.",
        ["Cuerpo de aceleración sucio", "Válvula IAC obstruida", "Fuga de vacío",
         "Falta de reaprendizaje tras limpieza"],
        "media",
        ["Ralentí muy alto o muy bajo", "Motor que se apaga al detenerse"],
        "Después de limpiar el cuerpo de aceleración hay que hacer el reaprendizaje de ralentí.",
    ),
    "P0562": _e(
        "Voltaje del sistema demasiado bajo.",
        "La tensión de alimentación cae por debajo del mínimo operativo.",
        ["Alternador fallando", "Batería agotada", "Correa floja", "Bornes sulfatados"],
        "alta",
        ["Luces tenues", "Arranque débil", "Múltiples códigos simultáneos"],
        "Un voltaje bajo dispara códigos falsos por todo el carro. Arréglalo antes de diagnosticar nada más.",
    ),
    "P0601": _e(
        "Error de checksum en la memoria interna de la ECU.",
        "La ECU detecta corrupción en su propia memoria de programa.",
        ["ECU dañada", "Flasheo interrumpido", "Voltaje inestable durante programación"],
        "critica",
        ["Motor no arranca", "Comportamiento errático", "Múltiples códigos sin sentido"],
    ),
    "P0606": _e(
        "Fallo del procesador de la ECU.",
        "Error interno del módulo de control del tren motriz.",
        ["ECU defectuosa", "Humedad en el módulo", "Mala conexión a tierra"],
        "critica",
        ["Modo de emergencia", "Motor que no arranca"],
    ),
    "P0700": _e(
        "Solicitud de luz de fallo desde el módulo de transmisión (TCM).",
        "Es un aviso, no un diagnóstico: el TCM tiene sus propios códigos que hay que leer aparte.",
        ["Cualquier fallo interno de la transmisión", "Solenoides", "Sensores de velocidad de la transmisión"],
        "alta",
        ["Cambios bruscos", "Transmisión en modo de emergencia", "Pérdida de marchas"],
        "Este código nunca viene solo. Hay que leer los códigos del TCM para saber qué pasa realmente.",
    ),
    "P0715": _e(
        "Circuito del sensor de velocidad de entrada de la transmisión.",
        "El TCM no puede medir la velocidad del eje de entrada.",
        ["Sensor dañado", "Cableado", "Nivel bajo de ATF", "Convertidor de par"],
        "alta",
        ["Cambios erráticos", "Modo de emergencia", "Velocímetro afectado"],
    ),
    "P0741": _e(
        "Embrague del convertidor de par — rendimiento o pegado abierto.",
        "El bloqueo del convertidor no se acopla como debería.",
        ["Solenoide TCC", "ATF degradado o bajo nivel", "Convertidor de par desgastado"],
        "alta",
        ["RPM altas en carretera", "Consumo elevado", "Vibración a velocidad constante"],
    ),
    "P2195": _e(
        "Señal del sensor A/F estancada en pobre (banco 1, sensor 1).",
        "El sensor de relación aire/combustible reporta pobre de forma fija, sin oscilar.",
        ["Sensor A/F agotado", "Fuga de escape antes del sensor", "Fuga de vacío",
         "Calefactor del sensor fallando", "Presión de combustible baja"],
        "media",
        ["Ralentí inestable", "Consumo elevado", "Pérdida de potencia"],
        "Muy común en Toyota. El sensor A/F no es un O2 normal: no lo sustituyas por uno genérico.",
    ),
    "P2196": _e(
        "Señal del sensor A/F estancada en rica (banco 1, sensor 1).",
        "El sensor A/F reporta mezcla rica de forma fija.",
        ["Sensor A/F contaminado", "Inyector goteando", "Presión de combustible alta"],
        "media",
        ["Consumo elevado", "Humo negro", "Olor a gasolina"],
    ),
    "P2238": _e(
        "Circuito de bombeo del sensor A/F — voltaje bajo (banco 1, sensor 1).",
        "Anomalía eléctrica en la corriente de bombeo del sensor de relación aire/combustible.",
        ["Sensor A/F dañado", "Cableado o conector corroído", "Fusible del calefactor"],
        "media",
        ["Consumo elevado", "Ralentí irregular"],
    ),
    "U0100": _e(
        "Pérdida de comunicación con el módulo de control del motor (ECM/PCM).",
        "Otro módulo dejó de recibir mensajes de la ECU por el bus CAN.",
        ["Cableado del bus CAN", "Conector corroído", "ECU sin alimentación",
         "Voltaje de batería bajo", "Módulo defectuoso"],
        "alta",
        ["Múltiples luces en el tablero", "Motor no arranca", "Instrumentos muertos"],
    ),
    "U0101": _e(
        "Pérdida de comunicación con el módulo de transmisión (TCM).",
        "El bus CAN no recibe los mensajes del TCM.",
        ["Cableado CAN", "TCM sin alimentación", "Conector dañado"],
        "alta",
        ["Transmisión en modo de emergencia", "Cambios bruscos"],
    ),
    "U0121": _e(
        "Pérdida de comunicación con el módulo de ABS.",
        "El bus CAN no recibe los mensajes del control de frenos antibloqueo.",
        ["Cableado CAN", "Fusible del ABS", "Módulo ABS defectuoso"],
        "alta",
        ["Luces de ABS y control de estabilidad encendidas", "Frenado normal pero sin ABS"],
    ),
    "C0035": _e(
        "Circuito del sensor de velocidad de rueda delantera izquierda.",
        "El módulo ABS no recibe señal válida de esa rueda.",
        ["Sensor de rueda sucio o dañado", "Anillo tonal (reluctor) roto",
         "Cableado desgastado por movimiento de la suspensión"],
        "media",
        ["Luz de ABS", "Control de estabilidad desactivado", "Velocímetro errático"],
    ),
    "B1310": _e(
        "Fallo en el módulo de control de carrocería (BCM).",
        "Error interno del módulo que gestiona luces, seguros, ventanas y accesorios.",
        ["BCM defectuoso", "Humedad o corrosión", "Voltaje inestable", "Mala tierra"],
        "media",
        ["Accesorios eléctricos erráticos", "Seguros o luces que no responden"],
    ),
}


# ---------------------------------------------------------------------------
# Decodificador estructural: da contexto útil para códigos que no están en la BD
# ---------------------------------------------------------------------------

_SISTEMA = {
    "P": "Tren motriz (motor y transmisión)",
    "B": "Carrocería (confort, seguridad, accesorios)",
    "C": "Chasis (frenos, dirección, suspensión)",
    "U": "Red / comunicación entre módulos",
}

_TIPO = {
    "0": "genérico SAE (común a todas las marcas)",
    "1": "específico del fabricante",
    "2": "específico del fabricante o genérico según el sistema",
    "3": "específico del fabricante o reservado",
}

_SUBSISTEMA_P = {
    "0": "Control general de combustible y aire",
    "1": "Medición de combustible y aire",
    "2": "Medición de combustible y aire (circuito de inyectores)",
    "3": "Sistema de encendido o fallo de encendido",
    "4": "Controles auxiliares de emisiones",
    "5": "Control de velocidad, ralentí y entradas auxiliares",
    "6": "Circuitos de salida de la ECU",
    "7": "Transmisión",
    "8": "Transmisión",
    "9": "Transmisión y control de tracción",
    "A": "Propulsión híbrida",
    "B": "Propulsión híbrida",
    "C": "Propulsión híbrida",
}


def decode_structure(code: str) -> dict[str, Any]:
    """Descompone un DTC en sus partes para dar contexto sin tenerlo en la BD."""
    code = (code or "").upper().strip()
    out: dict[str, Any] = {"formato_valido": False}
    if len(code) != 5 or code[0] not in _SISTEMA or not all(
        c in "0123456789ABCDEF" for c in code[1:]
    ):
        return out

    out["formato_valido"] = True
    out["sistema"] = _SISTEMA[code[0]]
    out["tipo"] = _TIPO.get(code[1], "desconocido")
    if code[0] == "P":
        out["subsistema"] = _SUBSISTEMA_P.get(code[2], "desconocido")
    return out


def lookup_dtc(code: str) -> dict[str, Any]:
    """Devuelve SIEMPRE un dict con la misma forma, esté o no el código en la BD."""
    normalized = (code or "").upper().strip().replace(" ", "")
    entry = DTC_DB.get(normalized)

    if entry:
        return {"code": normalized, "known": True, **entry}

    structure = decode_structure(normalized)
    if not structure["formato_valido"]:
        return {
            "code": normalized,
            "known": False,
            "desc": "Formato de código inválido.",
            "meaning": "Un DTC válido es una letra (P, B, C o U) seguida de 4 dígitos hexadecimales, por ejemplo P0420.",
            "causas": [],
            "severidad": "desconocida",
            "sintomas": [],
        }

    return {
        "code": normalized,
        "known": False,
        "desc": f"Código no catalogado en la base de datos local.",
        "meaning": (
            f"Por su estructura pertenece a: {structure['sistema']}. "
            f"Es un código {structure['tipo']}."
            + (f" Subsistema: {structure['subsistema']}." if "subsistema" in structure else "")
        ),
        "causas": [],
        "severidad": "desconocida",
        "sintomas": [],
        "estructura": structure,
        "nota": "Consulta el manual de servicio del vehículo para el significado exacto de este código.",
    }


def db_stats() -> dict[str, Any]:
    por_sistema: dict[str, int] = {}
    por_severidad: dict[str, int] = {}
    for code, entry in DTC_DB.items():
        por_sistema[code[0]] = por_sistema.get(code[0], 0) + 1
        sev = entry["severidad"]
        por_severidad[sev] = por_severidad.get(sev, 0) + 1
    return {"total": len(DTC_DB), "por_sistema": por_sistema, "por_severidad": por_severidad}