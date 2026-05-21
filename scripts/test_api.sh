#!/usr/bin/env bash
set -e

BASE_URL="http://localhost:8081"

echo "========================================="
echo "1) Healthcheck (Edge Proxy -> Sidecar -> App)"
echo "========================================="
curl -s "${BASE_URL}/" | jq .

echo ""
echo "========================================="
echo "2) Crear usuario en DynamoDB"
echo "========================================="
USER_RESPONSE=$(curl -s -X POST "${BASE_URL}/usuarios" \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan Pérez","email":"juan@example.com"}')
echo "$USER_RESPONSE" | jq .

USER_ID=$(echo "$USER_RESPONSE" | jq -r '.usuario.id')

echo ""
echo "========================================="
echo "3) Obtener usuario por ID"
echo "========================================="
curl -s "${BASE_URL}/usuarios/${USER_ID}" | jq .

echo ""
echo "========================================="
echo "4) Listar usuarios"
echo "========================================="
curl -s "${BASE_URL}/usuarios" | jq .

echo ""
echo "========================================="
echo "5) Enviar mensaje a SQS"
echo "========================================="
curl -s -X POST "${BASE_URL}/mensajes" \
  -H "Content-Type: application/json" \
  -d '{"mensaje":"Hola desde el test"}' | jq .

echo ""
echo "========================================="
echo "6) Recibir y borrar mensajes de SQS"
echo "========================================="
curl -s "${BASE_URL}/mensajes" | jq .

echo ""
echo "========================================="
echo "Tests finalizados correctamente."
echo "========================================="
