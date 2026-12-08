import time, json, math, random
import paho.mqtt.client as mqtt
from .config import settings

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(settings.mqtt_broker, 1883, 60)
client.loop_start()

t = 0.0
frame = 0
while True:
    pressure = 1013.25 * math.exp(-0.0001 * t) + random.gauss(0, 0.5)
    temp = 20.0 + 10 * math.sin(t / 10) + random.gauss(0, 0.1)
    accel = 9.81 + 50 * math.exp(-((t - 5)**2) / 2) + random.gauss(0, 0.2)

    payload = {
        "ts": time.time(),
        "src": "simulator",
        "frame_id": frame,
        "values": {
            "pressure_bar": round(pressure, 2),
            "temperature_c": round(temp, 2),
            "accel_g": round(accel, 2),
        },
    }
    client.publish("mcc/sim/telemetry", json.dumps(payload), qos=1)
    frame += 1
    t += 0.1
    time.sleep(0.1)
