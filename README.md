# Arquitectura Demo: Envoy Proxy + Sidecar + DynamoDB + SQS

Stack de prueba con Docker Compose que simula un entorno de microservicios usando:

| Componente      | Descripción                                              |
|-----------------|----------------------------------------------------------|
| **Edge Proxy**  | Envoy como API Gateway / punto de entrada (puerto 8081)  |
| **App Service** | Flask app que expone REST API                            |
| **Sidecar**     | Envoy como sidecar de la app (puerto 8080)               |
| **LocalStack**  | DynamoDB y SQS local (puerto 4566)                       |
| **AWS Init**    | Contenedor que crea tabla y cola al arrancar             |

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Cliente    │────▶│  Edge Proxy  │────▶│   Sidecar    │──┐
│   (curl)     │     │  (Envoy:80)  │     │ (Envoy:8080) │  │
└──────────────┘     └──────────────┘     └──────────────┘  │
                                                            │
                                    ┌───────────────────────┘
                                    │  localhost:5000 (mismo network ns)
                                    ▼
                             ┌──────────────┐
                             │  App Service │
                             │   (Flask)    │
                             └──────────────┘
                                    │
                                    ▼
                             ┌──────────────┐
                             │  LocalStack  │
                             │ DynamoDB/SQS │
                             │   (:4566)    │
                             └──────────────┘
```

---

## 🚀 Iniciar el stack

```bash
cd docker-envoy-sidecar-aws
docker compose up --build -d
```

Espera ~15-20 segundos a que `aws-init` cree la tabla y la cola.

### Verificar que todo está listo

```bash
docker compose logs aws-init   # debe decir "Recursos AWS creados correctamente"
docker compose ps              # todos en estado Up/Healthy
```

---

## 🧪 Probar la arquitectura

### Opción A: script automatizado (recomendado)

Requisito: tener `jq` instalado.

```bash
./scripts/test_api.sh
```

### Opción B: manual con curl

```bash
# 1. Healthcheck (pasa por Edge Proxy -> Sidecar -> App)
curl http://localhost:8081/

# 2. Crear usuario en DynamoDB
curl -X POST http://localhost:8081/usuarios \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan Pérez","email":"juan@example.com"}'

# 3. Listar usuarios
curl http://localhost:8081/usuarios

# 4. Enviar mensaje a SQS
curl -X POST http://localhost:8081/mensajes \
  -H "Content-Type: application/json" \
  -d '{"mensaje":"Hola desde SQS"}'

# 5. Recibir y borrar mensajes de SQS
curl http://localhost:8081/mensajes
```

### Opción C: verificar AWS local directamente

```bash
python3 scripts/verify_aws.py
```

---

## 🔍 Inspeccionar Envoy

### Estadísticas del edge proxy
```bash
curl http://localhost:9901/stats/prometheus 2>/dev/null | grep app_service_cluster
```

*(Nota: agrega `admin: address: socket_address: { address: 0.0.0.0, port_value: 9901 }` en la config si quieres exposición.)*

### Logs
```bash
# Edge proxy
docker compose logs -f edge-proxy

# Sidecar
docker compose logs -f app-sidecar

# App
docker compose logs -f app-service
```

---

## 🗂️ Estructura de archivos

```
docker-envoy-sidecar-aws/
├── docker-compose.yml
├── README.md
├── envoy-config/
│   ├── edge-envoy.yaml       # Config del API Gateway
│   └── sidecar-envoy.yaml    # Config del sidecar (filtro Lua + upstream local)
├── app-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py                # Flask + boto3 (DynamoDB & SQS)
└── scripts/
    ├── test_api.sh           # Test end-to-end con curl
    └── verify_aws.py         # Verificación directa a LocalStack
```

---

## 🧹 Limpiar todo

```bash
docker compose down -v        # borra contenedores y volúmenes
```

---

## 📝 Notas

- **LocalStack** emula DynamoDB y SQS; no requiere cuenta AWS real.
- El **sidecar** y la **app** comparten el *network namespace* (`network_mode: service:app-sidecar`), por eso la app se accede desde el sidecar como `127.0.0.1:5000`.
- El sidecar agrega un header `x-sidecar-processed: true` vía **Lua** para demostrar procesamiento de peticiones.
- El **edge proxy** usa `STRICT_DNS` para descubrir el sidecar por nombre Docker (`app-sidecar`).
