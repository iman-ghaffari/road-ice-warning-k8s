import os
import requests
from flask import Flask, request

app = Flask(__name__)
NTFY_URL = "https://ntfy.sh/" + os.environ["NTFY_TOPIC"]

@app.route("/notify", methods=["POST"])
def notify():
    message = request.json["message"]
    requests.post(NTFY_URL, data=message.encode("utf-8"),
                  headers={"Title": "Road Ice Warning"}, timeout=10)
    print("Notification sent:", message, flush=True)
    return {"status": "sent"}

app.run(host="0.0.0.0", port=8080)
