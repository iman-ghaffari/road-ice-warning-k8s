import os, json
import requests
import paho.mqtt.client as mqtt

PREFIX = os.environ["TOPIC_PREFIX"]
TEMP_LIMIT = float(os.environ["TEMP_LIMIT"])
NOTIFIER_URL = os.environ["NOTIFIER_URL"]
last_status = None

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT. Temperature limit:", TEMP_LIMIT, flush=True)
    client.subscribe(PREFIX + "/weather")

def on_message(client, userdata, msg):
    global last_status
    temp = json.loads(msg.payload)["temperature"]
    status = "ICE RISK" if temp <= TEMP_LIMIT else "OK"
    print(f"Temperature {temp} C -> {status}", flush=True)
    if status == "ICE RISK" and status != last_status:
        alert = f"Road ice warning in Oulu: {temp} C (limit {TEMP_LIMIT} C)"
        client.publish(PREFIX + "/alerts", alert)
        try:
            requests.post(NOTIFIER_URL, json={"message": alert}, timeout=10)
        except Exception as e:
            print("Notifier error:", e, flush=True)
    last_status = status

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(os.environ["MQTT_HOST"], int(os.environ["MQTT_PORT"]))
client.loop_forever()
