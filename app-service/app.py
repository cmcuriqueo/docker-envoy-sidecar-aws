import os
import uuid
import json
from flask import Flask, request, jsonify
import boto3

app = Flask(__name__)

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
DDB_ENDPOINT = os.getenv("DYNAMODB_ENDPOINT", "http://localstack:4566")
SQS_ENDPOINT = os.getenv("SQS_ENDPOINT", "http://localstack:4566")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "http://localstack:4566/000000000000/mi-cola")

# Cliente DynamoDB
dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    endpoint_url=DDB_ENDPOINT,
)
usuarios_table = dynamodb.Table("Usuarios")

# Cliente SQS
sqs = boto3.client(
    "sqs",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    endpoint_url=SQS_ENDPOINT,
)


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "app-service"})


@app.route("/usuarios", methods=["POST"])
def crear_usuario():
    data = request.get_json(force=True)
    user_id = str(uuid.uuid4())
    item = {
        "id": user_id,
        "nombre": data.get("nombre", ""),
        "email": data.get("email", ""),
    }
    usuarios_table.put_item(Item=item)
    return jsonify({"mensaje": "Usuario creado", "usuario": item}), 201


@app.route("/usuarios/<user_id>", methods=["GET"])
def obtener_usuario(user_id):
    resp = usuarios_table.get_item(Key={"id": user_id})
    item = resp.get("Item")
    if not item:
        return jsonify({"error": "Usuario no encontrado"}), 404
    return jsonify(item)


@app.route("/usuarios", methods=["GET"])
def listar_usuarios():
    # Scan simple para demo
    resp = usuarios_table.scan()
    return jsonify(resp.get("Items", []))


@app.route("/mensajes", methods=["POST"])
def enviar_mensaje():
    data = request.get_json(force=True)
    body = data.get("mensaje", "")
    sqs.send_message(QueueUrl=SQS_QUEUE_URL, MessageBody=body)
    return jsonify({"mensaje": "Mensaje enviado a SQS", "body": body}), 201


@app.route("/mensajes", methods=["GET"])
def recibir_mensajes():
    resp = sqs.receive_message(QueueUrl=SQS_QUEUE_URL, MaxNumberOfMessages=10)
    messages = resp.get("Messages", [])
    # Borrar los mensajes recibidos para no re-procesarlos
    for msg in messages:
        sqs.delete_message(QueueUrl=SQS_QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])
    return jsonify({"mensajes_recibidos": len(messages), "mensajes": messages})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
