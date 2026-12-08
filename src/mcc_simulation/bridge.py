import json
import paho.mqtt.client as mqtt
from kafka import KafkaProducer
from .config import settings

producer = KafkaProducer(
    bootstrap_servers=settings.kafka_bootstrap,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

def on_connect(client, userdata, flags, rc, properties):
    client.subscribe("mcc/sim/telemetry", qos=1)

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode())
    producer.send("mcc.telemetry", payload)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(settings.mqtt_broker, 1883, 60)
client.loop_forever()
