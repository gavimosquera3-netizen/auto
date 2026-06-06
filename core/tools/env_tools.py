import os
import platform
import datetime


def get_env(name: str) -> dict:
    """Get environment variable value."""
    return {"name": name, "value": os.environ.get(name, ""), "exists": name in os.environ}


def set_env(name: str, value: str) -> dict:
    """Set environment variable for current session."""
    os.environ[name] = value
    return {"name": name, "value": value, "success": True}


def list_env(prefix: str = "") -> dict:
    """List environment variables (optionally filtered by prefix)."""
    envs = {k: v for k, v in sorted(os.environ.items()) if k.startswith(prefix)}
    return {"count": len(envs), "variables": envs}


def current_time() -> dict:
    """Get current date and time."""
    now = datetime.datetime.now()
    return {
        "iso": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "timezone": datetime.datetime.now(datetime.timezone.utc).astimezone().tzname(),
        "timestamp": now.timestamp()
    }


def os_info() -> dict:
    """Get detailed OS information."""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "hostname": platform.node(),
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "user": os.environ.get("USER", os.environ.get("USERNAME", "")),
        "home": os.path.expanduser("~"),
        "cwd": os.getcwd()
    }


TOOLS = [
    {
        "name": "get_env",
        "description": "Obtiene el valor de una variable de entorno.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nombre de la variable"}
            },
            "required": ["name"]
        },
        "handler": get_env
    },
    {
        "name": "set_env",
        "description": "Establece una variable de entorno para la sesión actual.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nombre de la variable"},
                "value": {"type": "string", "description": "Valor"}
            },
            "required": ["name", "value"]
        },
        "handler": set_env
    },
    {
        "name": "list_env",
        "description": "Lista variables de entorno, opcionalmente filtradas por prefijo.",
        "parameters": {
            "type": "object",
            "properties": {
                "prefix": {"type": "string", "description": "Prefijo para filtrar", "default": ""}
            },
            "required": []
        },
        "handler": list_env
    },
    {
        "name": "current_time",
        "description": "Obtiene la fecha y hora actual del sistema.",
        "parameters": {"type": "object", "properties": {}},
        "handler": current_time
    },
    {
        "name": "os_info",
        "description": "Obtiene información detallada del sistema operativo.",
        "parameters": {"type": "object", "properties": {}},
        "handler": os_info
    }
]
