import os, json, time
import requests
import paho.mqtt.client as mqtt

MQTT_URL = os.environ["MQTT_URL"]
MQTT_PORT = int(os.environ["MQTT_PORT"])
TOPIC = os.environ["TOPIC_PREFIX"] + "/weather"
INTERVAL = int(os.environ.get("INTERVAL", "30"))
# Oulu, Finland
API = "https://api.open-meteo.com/v1/forecast?latitude=65.01&longitude=25.47&current=temperature_2m,precipitation"

client = mqtt.Client()
client.tls_set("ca.crt")
client.tls_insecure_set(True)
client.connect(MQTT_URL, MQTT_PORT)
client.loop_start()

while True:
    current = requests.get(API, timeout=10).json()["current"]
    data = {"temperature": current["temperature_2m"], "precipitation": current["precipitation"]}
    client.publish(TOPIC, json.dumps(data))
    print("Sent:", data, flush=True)
    time.sleep(INTERVAL)
