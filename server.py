from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit
from collections import deque
from datetime import datetime

app = Flask(__name__)
socketio = SocketIO(app)

# Almacenar las últimas 10 lecturas
log = deque(maxlen=10)
message_count = 0

# HTML del dashboard
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard IoT</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.7.4/socket.io.min.js"></script>
    <style>
        body {
            background-color: #121212;
            color: #ffffff;
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .card {
            background: #1e1e1e;
            border-radius: 8px;
            padding: 16px;
            margin: 8px;
            width: 300px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }
        .alert {
            color: #ff5252;
        }
    </style>
</head>
<body>
    <h1>Dashboard IoT</h1>
    <div id="connection-status">Estado: Desconectado</div>
    <div id="message-count">Mensajes recibidos: 0</div>
    <div id="data" class="card">Esperando datos...</div>
    <div id="log" class="card">Log:</div>

    <script>
        const socket = io();
        const log = [];

        document.getElementById('connection-status').innerText = 'Estado: Conectado';

        socket.on('sensor_update', (data) => {
            const { device_id, temperature_c, power_w, cpu_percent, fan_rpm } = data;
            const timestamp = new Date().toLocaleTimeString();

            // Actualizar datos
            document.getElementById('data').innerHTML = `
                <b>${device_id}</b><br>
                Temperatura: <span class="${temperature_c > 30 ? 'alert' : ''}">${temperature_c}°C</span><br>
                Consumo: ${power_w}W<br>
                CPU: ${cpu_percent}%<br>
                Fan: ${fan_rpm} RPM<br>
                Última actualización: ${timestamp}
            `;

            // Actualizar contador de mensajes
            const countElement = document.getElementById('message-count');
            const count = parseInt(countElement.innerText.split(': ')[1]) + 1;
            countElement.innerText = `Mensajes recibidos: ${count}`;

            // Actualizar log
            log.unshift(`[${timestamp}] ${device_id}: ${temperature_c}°C, ${power_w}W, ${cpu_percent}%, ${fan_rpm} RPM`);
            if (log.length > 10) log.pop();
            document.getElementById('log').innerHTML = `<b>Log:</b><br>${log.join('<br>')}`;
        });

        socket.on('disconnect', () => {
            document.getElementById('connection-status').innerText = 'Estado: Desconectado';
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(DASHBOARD_HTML)

@socketio.on('connect')
def handle_connect():
    print('Cliente conectado')

@socketio.on('disconnect')
def handle_disconnect():
    print('Cliente desconectado')

# Endpoint para recibir datos de sensores
@app.route('/api/sensor', methods=['POST'])
def sensor_data():
    from flask import request
    global message_count
    data = request.get_json()
    message_count += 1

    # Agregar al log
    log.appendleft({
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        **data
    })

    socketio.emit('sensor_update', data)
    return '', 200

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)