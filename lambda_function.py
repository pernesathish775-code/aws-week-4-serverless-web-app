import json
import uuid
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("week4-tasks")

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
    "Content-Type": "application/json",
}

def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body),
    }

def lambda_handler(event, context):
    # Handle HTTP API (v2) and REST API (v1) formats
    method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod", "")
    )
    if method == "OPTIONS":
        return response(200, {"message": "OK"})

    try:
        if method == "GET":
            result = table.scan()
            items = result.get("Items", [])
            items.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
            return response(200, {"tasks": items})

        if method == "POST":
            body = json.loads(event.get("body") or "{}")
            title = (body.get("title") or "").strip()
            if not title:
                return response(400, {"error": "Task title is required"})

            item = {
                "id": str(uuid.uuid4()),
                "title": title,
                "createdAt": datetime.now(timezone.utc).isoformat(),
            }
            table.put_item(Item=item)
            return response(201, {"task": item})

        if method == "DELETE":
            params = event.get("queryStringParameters") or {}
            task_id = params.get("id")
            if not task_id:
                return response(400, {"error": "id query parameter is required"})

            table.delete_item(Key={"id": task_id})
            return response(200, {"deleted": task_id})

        return response(405, {"error": f"Method {method} not allowed"})

    except Exception as e:
        return response(500, {"error": str(e)})