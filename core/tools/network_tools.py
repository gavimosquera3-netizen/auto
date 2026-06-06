import subprocess
import platform
import socket
import requests


def ping(host: str = "8.8.8.8", count: int = 3) -> dict:
    """Ping a host to check connectivity."""
    try:
        param = "-n" if platform.system() == "Windows" else "-c"
        result = subprocess.run(
            ["ping", param, str(count), host],
            capture_output=True, text=True, timeout=15
        )
        return {
            "success": result.returncode == 0,
            "output": result.stdout + result.stderr
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def port_check(host: str = "localhost", port: int = 80, timeout: int = 3) -> dict:
    """Check if a TCP port is open on a host."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return {
            "host": host,
            "port": port,
            "open": result == 0
        }
    except Exception as e:
        return {"host": host, "port": port, "open": False, "error": str(e)}


def network_info() -> dict:
    """Get network interfaces and IPs."""
    import psutil
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        interfaces = {}
        for name, addr_list in addrs.items():
            interfaces[name] = {
                "isup": stats[name].isup if name in stats else False,
                "speed": stats[name].speed if name in stats else 0,
                "addresses": [{"family": str(a.family), "address": a.address, "netmask": a.netmask} for a in addr_list]
            }
        return {"interfaces": interfaces}
    except Exception as e:
        return {"error": str(e)}


def public_ip() -> dict:
    """Get public IP address."""
    try:
        resp = requests.get("https://api.ipify.org?format=json", timeout=10)
        return resp.json()
    except Exception as e:
        try:
            resp = requests.get("https://ident.me/.json", timeout=10)
            return resp.json()
        except:
            return {"error": str(e)}


TOOLS = [
    {
        "name": "ping",
        "description": "Ping a un host para verificar conectividad de red.",
        "parameters": {
            "type": "object",
            "properties": {
                "host": {"type": "string", "description": "Host a pinguear", "default": "8.8.8.8"},
                "count": {"type": "integer", "description": "Número de pings", "default": 3}
            },
            "required": []
        },
        "handler": ping
    },
    {
        "name": "port_check",
        "description": "Verifica si un puerto TCP está abierto en un host.",
        "parameters": {
            "type": "object",
            "properties": {
                "host": {"type": "string", "description": "Host", "default": "localhost"},
                "port": {"type": "integer", "description": "Puerto TCP"},
                "timeout": {"type": "integer", "description": "Timeout en segundos", "default": 3}
            },
            "required": ["port"]
        },
        "handler": port_check
    },
    {
        "name": "network_info",
        "description": "Obtiene información de interfaces de red, IPs y estado.",
        "parameters": {"type": "object", "properties": {}},
        "handler": network_info
    },
    {
        "name": "public_ip",
        "description": "Obtiene la IP pública del equipo.",
        "parameters": {"type": "object", "properties": {}},
        "handler": public_ip
    }
]
