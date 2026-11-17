import requests
import sys

BASE = "https://localhost:8443"
CERTIFICADO = "certificado.pem"  # Ruta al certificado público


def mostrar_menu():
    while True:
        print("\n" + "=" * 45)
        print("       MENÚ CLIENTE - BITÁCORA HTTPS")
        print("=" * 45)
        print("1. Crear una nueva incidencia (POST)")
        print("2. Consultar TODAS las incidencias (GET)")
        print("3. Consultar incidencias con filtros (GET)")
        print("4. Modificar estado de incidencia (PATCH)")
        print("5. Reemplazar incidencia completa (PUT)")
        print("6. Consultar ID inexistente (GET 404)")
        print("7. Consultar auditoría del servidor")
        print("8. Salir")
        print("=" * 45)

        opcion = input("Selecciona una opción (1-8): ")

        # En cada llamada a requests, agregamos verify=CERTIFICADO
        if opcion == "1":
            print("\n--- CREANDO INCIDENCIA ---")
            tipo = input("Tipo (ej. alerta, vulnerabilidad): ") or "alerta"
            desc = input("Descripción: ") or "Escaneo de puertos"

            r = requests.post(f"{BASE}/incidencias",
                              json={"tipo": tipo, "descripcion": desc},
                              verify=CERTIFICADO, timeout=10)
            print(f"Código de estado POST: {r.status_code}")
            if r.status_code in (200, 201):
                print(f"ID creado: {r.json().get('id')}")
            else:
                print("Respuesta:", r.json())

        elif opcion == "2":
            print("\n--- CONSULTANDO TODAS LAS INCIDENCIAS ---")
            r = requests.get(f"{BASE}/incidencias", verify=CERTIFICADO, timeout=10)
            if r.status_code == 200:
                incidencias = r.json()
                print(f"Total registradas: {len(incidencias)}")
                for inc in incidencias:
                    print(
                        f" - ID: {inc['id']} | Tipo: {inc['tipo']} | Estado: {inc['estado']} | Desc: {inc['descripcion']}")
            else:
                print("Error al consultar:", r.json())

        elif opcion == "3":
            print("\n--- CONSULTANDO INCIDENCIAS CON FILTRO ---")
            tipo = input("Filtrar por tipo (Enter para omitir): ")
            estado = input("Filtrar por estado (Enter para omitir): ")

            params = {}
            if tipo: params["tipo"] = tipo
            if estado: params["estado"] = estado

            r = requests.get(f"{BASE}/incidencias", params=params, verify=CERTIFICADO, timeout=10)
            if r.status_code == 200:
                incidencias = r.json()
                print(f"Resultados encontrados: {len(incidencias)}")
                for inc in incidencias:
                    print(inc)
            else:
                print("Error al consultar:", r.json())

        elif opcion == "4":
            print("\n--- MODIFICANDO INCIDENCIA (PATCH) ---")
            id_inc = input("ID de la incidencia a modificar: ")
            estado = input("Nuevo estado (abierta, en_proceso, resuelta): ")

            r = requests.patch(f"{BASE}/incidencias/{id_inc}",
                               json={"estado": estado},
                               verify=CERTIFICADO, timeout=10)
            print(f"Código de estado PATCH: {r.status_code}")
            print("Respuesta:", r.json())

        elif opcion == "5":
            print("\n--- REEMPLAZANDO INCIDENCIA (PUT) ---")
            id_inc = input("ID de la incidencia a reemplazar: ")
            tipo = input("Nuevo tipo: ") or "vulnerabilidad"
            desc = input("Nueva descripción: ") or "Actualización forzada por PUT"

            r = requests.put(f"{BASE}/incidencias/{id_inc}",
                             json={"tipo": tipo, "descripcion": desc},
                             verify=CERTIFICADO, timeout=10)
            print(f"Código de estado PUT: {r.status_code}")
            print("Respuesta:", r.json())

        elif opcion == "6":
            print("\n--- CONSULTANDO ID INEXISTENTE ---")
            r = requests.get(f"{BASE}/incidencias/999", verify=CERTIFICADO, timeout=10)
            print(f"Código de estado: {r.status_code}")
            if r.status_code == 404:
                print("Error esperado:", r.json().get("error"))

        elif opcion == "7":
            print("\n--- AUDITORÍA DEL SERVIDOR ---")
            r_cont = requests.get(f"{BASE}/contadores", verify=CERTIFICADO, timeout=10)
            r_logs = requests.get(f"{BASE}/logs", verify=CERTIFICADO, timeout=10)

            print("Contadores:", r_cont.json())
            if r_logs.status_code == 200:
                print("Últimos 3 Logs:", r_logs.json()[-3:])

        elif opcion == "8":
            print("\nSaliendo del cliente...")
            sys.exit(0)

        else:
            print("\nOpción no válida. Por favor, elige un número del 1 al 8.")


if __name__ == "__main__":
    mostrar_menu()