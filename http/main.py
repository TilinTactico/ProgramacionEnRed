import http.server
import ssl
import repositorio
from manejador import Manejador


def iniciar_servidor(host="localhost", puerto=8443):
    repositorio.cargar()

    servidor = http.server.HTTPServer((host, puerto), Manejador)

    # --- Inicia configuración HTTPS ---
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.load_cert_chain("certificado.pem", "llave.pem")
    servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)



    print(f"Servidor HTTPS iniciado. Escuchando en https://{host}:{puerto}")

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nApagando el servidor...")
        servidor.server_close()


if __name__ == "__main__":
    iniciar_servidor()