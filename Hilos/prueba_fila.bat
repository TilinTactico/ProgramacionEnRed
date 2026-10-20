@echo off
echo Iniciando prueba de concurrencia LA FILA...

:: El comando 'start' lanza los procesos al mismo tiempo sin esperar a que termine el anterior
:: 'cmd /k' abre una nueva terminal y la mantiene abierta para que puedas leer la respuesta
start cmd /k "python cliente_fila_tcp.py"
start cmd /k "python cliente_fila_tcp.py"

:: Pausa de 1 segundo para asegurar que los hilos TCP terminen de procesar en el servidor
timeout /t 1 /nobreak > NUL

:: Lanza la consulta UDP
start cmd /k "python cliente_fila_udp.py"

echo Ventanas de clientes desplegadas.