# TLS certificates (not included in this repository)

Generate a test CA and server certificate, for example with OpenSSL:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 365 -keyout ca.key -out ca.crt -subj "/CN=demo-ca"
openssl req -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=your-mqtt.2.rahtiapp.fi"
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365
```

Then create the Secret used by the broker:

```bash
oc create secret generic mosquitto-certs --from-file=ca.crt --from-file=server.crt --from-file=server.key
```

Copy `ca.crt` into `local/weather-fetcher/` and `local/alert-listener/` so the local services can connect over TLS.
