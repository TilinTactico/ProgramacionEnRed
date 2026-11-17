import http.server
import json
import time
from urllib.parse import urlparse, parse_qs
import repositorio


class Manejador(http.server.BaseHTTPRequestHandler):

    def _leer_json(self):
        try:
            tam = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(tam).decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            return None

    def _enviar(self, codigo, datos=None):
        cuerpo = b"" if datos is None else json.dumps(datos, ensure_ascii=False).encode("utf-8")

        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()

        if self.command != "HEAD":
            self.wfile.write(cuerpo)

        repositorio.registrar_auditoria(self.command, self.path, codigo)

    def do_HEAD(self):
        url = urlparse(self.path)
        if url.path in ("/", "/incidencias", "/logs", "/contadores"):
            self._enviar(200)
        else:
            self._enviar(404)

    def do_GET(self):
        url = urlparse(self.path)
        parametros = parse_qs(url.query)

        if url.path == "/":
            self._enviar(200, {
                "servicio": "Bitácora de incidencias",
                "rutas": [
                    "GET /incidencias", "GET /incidencias/<id>",
                    "POST /incidencias", "PATCH /incidencias/<id>",
                    "PUT /incidencias/<id>", "DELETE /incidencias/<id>",
                    "GET /logs", "GET /contadores"
                ]
            })
        elif url.path == "/incidencias":
            lista = repositorio.incidencias
            if "tipo" in parametros:
                lista = [i for i in lista if i["tipo"] == parametros["tipo"][0]]
            if "estado" in parametros:
                lista = [i for i in lista if i["estado"] == parametros["estado"][0]]
            self._enviar(200, lista)
        elif url.path.startswith("/incidencias/"):
            try:
                buscado = int(url.path.split("/")[2])
            except ValueError:
                self._enviar(400, {"error": "id debe ser entero"})
                return

            for inc in repositorio.incidencias:
                if inc["id"] == buscado:
                    self._enviar(200, inc)
                    return
            self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})
        elif url.path == "/logs":
            self._enviar(200, repositorio.logs)
        elif url.path == "/contadores":
            self._enviar(200, repositorio.contadores)
        else:
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/incidencias":
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return

        faltan = [c for c in ("tipo", "descripcion") if c not in datos]
        if faltan:
            self._enviar(400, {"error": f"faltan campos: {', '.join(faltan)}"})
            return

        estado = datos.get("estado", "abierta")
        if estado not in repositorio.ESTADOS_PERMITIDOS:
            self._enviar(400, {"error": f"estado inválido. Use: {', '.join(repositorio.ESTADOS_PERMITIDOS)}"})
            return

        incidencia = {
            "id": repositorio.siguiente_id,
            "tipo": str(datos["tipo"]),
            "descripcion": str(datos["descripcion"]),
            "estado": estado,
            "hora": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        repositorio.siguiente_id += 1
        repositorio.incidencias.append(incidencia)
        repositorio.registrar_tipo_incidencia(incidencia["tipo"])
        repositorio.guardar()

        self._enviar(201, incidencia)

    def do_PATCH(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return

        try:
            buscado = int(url.path.split("/")[2])
        except ValueError:
            self._enviar(400, {"error": "id debe ser entero"})
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return

        if "estado" in datos and datos["estado"] not in repositorio.ESTADOS_PERMITIDOS:
            self._enviar(400, {"error": f"estado inválido. Use: {', '.join(repositorio.ESTADOS_PERMITIDOS)}"})
            return

        for inc in repositorio.incidencias:
            if inc["id"] == buscado:
                for campo in ("tipo", "descripcion", "estado"):
                    if campo in datos:
                        inc[campo] = str(datos[campo])
                repositorio.guardar()
                self._enviar(200, inc)
                return

        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})

    def do_PUT(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return

        try:
            buscado = int(url.path.split("/")[2])
        except ValueError:
            self._enviar(400, {"error": "id debe ser entero"})
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return

        faltan = [c for c in ("tipo", "descripcion") if c not in datos]
        if faltan:
            self._enviar(400, {"error": f"faltan campos para PUT: {', '.join(faltan)}"})
            return

        for inc in repositorio.incidencias:
            if inc["id"] == buscado:
                inc["tipo"] = str(datos["tipo"])
                inc["descripcion"] = str(datos["descripcion"])
                inc["estado"] = "abierta"
                repositorio.guardar()
                self._enviar(200, inc)
                return

        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})

    def do_DELETE(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return

        try:
            buscado = int(url.path.split("/")[2])
        except ValueError:
            self._enviar(400, {"error": "id debe ser entero"})
            return

        for i, inc in enumerate(repositorio.incidencias):
            if inc["id"] == buscado:
                del repositorio.incidencias[i]
                repositorio.guardar()
                self._enviar(204)
                return

        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})