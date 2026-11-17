import json
import time

ARCHIVO = "incidencias.json"
ESTADOS_PERMITIDOS = ("abierta", "en_proceso", "resuelta")

# Estado en memoria
incidencias = []
siguiente_id = 1
logs = []
contadores = {
    "peticiones_totales": 0,
    "por_metodo": {"GET": 0, "POST": 0, "PATCH": 0, "DELETE": 0, "HEAD": 0, "PUT": 0},
    "por_familia": {"2xx": 0, "4xx": 0, "5xx": 0},
    "incidencias_por_tipo": {"alerta": 0, "vulnerabilidad": 0, "incidente": 0},
}

def cargar():
    global incidencias, siguiente_id
    try:
        with open(ARCHIVO, encoding="utf-8") as f:
            datos = json.load(f)
            if datos:
                incidencias.extend(datos)
                siguiente_id = max(i["id"] for i in datos) + 1
    except (FileNotFoundError, json.JSONDecodeError):
        pass

def guardar():
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(incidencias, f, ensure_ascii=False, indent=2)

def registrar_auditoria(metodo, ruta, codigo):
    logs.append({
        "hora": time.strftime("%H:%M:%S"),
        "metodo": metodo,
        "ruta": ruta,
        "codigo": codigo
    })
    contadores["peticiones_totales"] += 1
    contadores["por_metodo"][metodo] = contadores["por_metodo"].get(metodo, 0) + 1
    contadores["por_familia"][f"{codigo // 100}xx"] += 1

def registrar_tipo_incidencia(tipo):
    contadores["incidencias_por_tipo"][tipo] = contadores["incidencias_por_tipo"].get(tipo, 0) + 1