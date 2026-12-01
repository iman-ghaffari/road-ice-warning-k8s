import os
import paho.mqtt.client as mqtt

TOPIC = os.environ["TOPIC_PREFIX"] + "/alerts"

def on_connect(client, userdata, flags, rc):
    print("Connected. Listening for alerts on", TOPIC, flush=True)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    print("ALERT:", msg.payload.decode(), flush=True)

client = mqtt.Client()
client.tls_set("ca.crt")
client.tls_insecure_set(True)
client.on_connect = on_connect
client.on_message = on_message
client.connect(os.environ["MQTT_URL"], int(os.environ["MQTT_PORT"]))
client.loop_forever()
