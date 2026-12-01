# Road Ice Warning – Microservices on Kubernetes

A small distributed system that checks the current weather in Oulu, Finland, and warns drivers when the road may be icy.
Services run partly on a local machine (Docker Compose) and partly in a Kubernetes / OpenShift cluster (CSC Rahti), and talk to each other over **MQTT with TLS** and **HTTP**.

Built as the final project of the *Software-Defined Systems* course, University of Oulu (autumn 2026).

![Architecture](docs/arch.png)

## How it works

1. **weather-fetcher** (local) gets the current temperature from the Open-Meteo API every 30 s and publishes it to MQTT topic `<prefix>/weather`.
2. **mosquitto** (Rahti) is the MQTT broker, exposed through an OpenShift Route on port 443 with TLS passthrough.
3. **road-condition** (Rahti) subscribes to the weather data and compares it with `TEMP_LIMIT` from a **ConfigMap**. Below the limit it publishes an alert to `<prefix>/alerts` and calls the notifier.
4. **notifier** (Rahti) is a small Flask service behind an internal **Service**. It sends a push notification through **ntfy.sh**; the ntfy topic is stored in a **Secret**.
5. **alert-listener** (local) subscribes to `<prefix>/alerts` and prints the warnings.

Changing `TEMP_LIMIT` in the ConfigMap changes the behaviour without rebuilding any image.

## Tech stack

Python · Flask · paho-mqtt · Docker · Docker Compose · Kubernetes / OpenShift (Deployment, Service, Route, ConfigMap, Secret) · Eclipse Mosquitto · MQTT over TLS · REST · Open-Meteo API · ntfy.sh

## Repository layout

```
local/                 Docker Compose services (weather-fetcher, alert-listener)
rahti/                 Kubernetes manifests and cloud services (road-condition, notifier)
rahti/mosquitto/       MQTT broker manifest and certificate instructions
docs/arch.png          Architecture diagram
```

## Run it

**Prerequisites:** Docker, the `oc` CLI, an OpenShift project (e.g. CSC Rahti), a Docker Hub account and the ntfy app on your phone.

**1. Build and push the cloud images**

```bash
docker build -t YOUR_DOCKERHUB_USER/road-condition:1.0 rahti/road-condition
docker build -t YOUR_DOCKERHUB_USER/notifier:1.0 rahti/notifier
docker push YOUR_DOCKERHUB_USER/road-condition:1.0
docker push YOUR_DOCKERHUB_USER/notifier:1.0
```

Then set your image names in `rahti/project.yaml`.

**2. Deploy the MQTT broker**

Create the TLS certificates and the `mosquitto-certs` Secret as described in `rahti/mosquitto/certs.example.md`, set your Route host in `rahti/mosquitto/mosquitto.yaml`, and apply it:

```bash
oc apply -f rahti/mosquitto/mosquitto.yaml
```

**3. Deploy the application services**

```bash
cp rahti/secret.example.yaml rahti/secret.yaml   # set your own ntfy topic
oc apply -f rahti/secret.yaml
oc apply -f rahti/project.yaml
oc get pods
```

Subscribe to the same ntfy topic in the ntfy phone app.

**4. Start the local services**

```bash
cd local
cp .env.example .env        # set MQTT_URL and TOPIC_PREFIX
docker compose up --build
```

**5. Change the threshold without a rebuild**

```bash
# edit TEMP_LIMIT in rahti/project.yaml
oc apply -f rahti/project.yaml
oc rollout restart deployment/road-condition
oc logs deployment/road-condition
```

## Notes

Certificates, keys and real secrets are not included in this repository; example files show where they go.
