#!/usr/bin/env python3
"""
Script auxiliar para verificar directamente los recursos en LocalStack
sin pasar por Envoy (útil para debugging).
"""
import boto3

ENDPOINT = "http://localhost:4566"

# DynamoDB
ddb = boto3.client("dynamodb", endpoint_url=ENDPOINT, region_name="us-east-1",
                   aws_access_key_id="test", aws_secret_access_key="test")
print("=== Tablas DynamoDB ===")
print(ddb.list_tables()["TableNames"])

# SQS
sqs = boto3.client("sqs", endpoint_url=ENDPOINT, region_name="us-east-1",
                   aws_access_key_id="test", aws_secret_access_key="test")
print("\n=== Colas SQS ===")
queues = sqs.list_queues()
print(queues.get("QueueUrls", []))
