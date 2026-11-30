"""Starter AWS Lambda API for TRINETRA. Python 3.12 + boto3.
Deploy behind API Gateway with a least-privilege execution role.
"""
import json, os, uuid, datetime
import boto3
from botocore.exceptions import ClientError

ddb = boto3.resource("dynamodb")
s3 = boto3.client("s3")
TABLE = os.environ.get("COMPLAINTS_TABLE", "trinetra-complaints")

def response(status, body):
    return {"statusCode": status, "headers": {"Content-Type":"application/json", "Access-Control-Allow-Origin": os.environ.get("CORS_ORIGIN", "*")}, "body": json.dumps(body)}

def handler(event, context):
    method = event.get("httpMethod", "GET")
    path = event.get("path", "/")
    if method == "GET" and path.endswith("/health"):
        return response(200, {"service":"trinetra-api", "mode":"aws-lambda", "status":"ok"})
    if method == "POST" and path.endswith("/complaints"):
        try: body = json.loads(event.get("body") or "{}")
        except json.JSONDecodeError: return response(400, {"error":"Invalid JSON"})
        required = ["title", "description", "category", "city"]
        missing = [k for k in required if not str(body.get(k, "")).strip()]
        if missing: return response(400, {"error":"Missing required fields", "fields":missing})
        complaint_id = "TRI-" + uuid.uuid4().hex[:10].upper()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        item = {"complaintId":complaint_id, "title":body["title"], "description":body["description"], "category":body["category"], "city":body["city"], "status":"Submitted", "createdAt":now, "history":[{"status":"Submitted", "at":now}]}
        try: ddb.Table(TABLE).put_item(Item=item, ConditionExpression="attribute_not_exists(complaintId)")
        except ClientError as exc: return response(500, {"error":"Could not save complaint", "detail":exc.response.get("Error",{}).get("Code")})
        return response(201, item)
    return response(404, {"error":"Route not implemented in starter backend", "path":path})
