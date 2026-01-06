from datetime import datetime
import json


def json_serialize(obj):
    """Custom JSON serializer for datetime objects"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


def format_response(data, message: str = "Success", status: str = "success"):
    """Standard API response format"""
    return {
        "status": status,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }


def error_response(message: str, status_code: int = 400):
    """Standard error response format"""
    return {
        "status": "error",
        "error": message,
        "status_code": status_code,
        "timestamp": datetime.utcnow().isoformat()
    }
