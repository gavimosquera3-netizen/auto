import subprocess
import shlex
import platform
import psutil
import os


def run_command(command: str, timeout: int = 30, shell: bool = False, workdir: str | None = None) -> dict:
    """Execute a command on the system."""
    try:
        if not shell and platform.system() == "Windows":
            result = subprocess.run(
                ["cmd.exe", "/c", command],
                capture_output=True, text=True, timeout=timeout,
                cwd=workdir
            )
        elif not shell:
            result = subprocess.run(
                ["bash", "-c", command],
                capture_output=True, text=True, timeout=timeout,
                cwd=workdir
            )
        else:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=timeout,
                shell=True, cwd=workdir
            )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "success": result.returncode == 0
        }
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": f"Command timed out after {timeout}s", "returncode": -1, "success": False}
    except Exception as e:
        return {"stdout": "", "stderr": str(e), "returncode": -1, "success": False}


def system_info() -> dict:
    """Get system information."""
    uname = platform.uname()
    return {
        "system": uname.system,
        "node": uname.node,
        "release": uname.release,
        "version": uname.version,
        "machine": uname.machine,
        "processor": uname.processor,
        "cpu_count": psutil.cpu_count(),
        "memory": {
            "total_gb": round(psutil.virtual_memory().total / (1024**3), 1),
            "available_gb": round(psutil.virtual_memory().available / (1024**3), 1),
            "percent_used": psutil.virtual_memory().percent
        },
        "disk": {
            "total_gb": round(psutil.disk_usage('/').total / (1024**3), 1),
            "free_gb": round(psutil.disk_usage('/').free / (1024**3), 1),
            "percent_used": psutil.disk_usage('/').percent
        },
        "platform": platform.platform()
    }


def list_processes() -> list[dict]:
    """List running processes."""
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return sorted(procs, key=lambda x: x.get('cpu_percent', 0) or 0, reverse=True)[:50]


def notify(title: str, message: str) -> dict:
    """Show a desktop notification."""
    system = platform.system()
    try:
        if system == "Linux":
            subprocess.run(["notify-send", title, message], timeout=5)
        elif system == "Windows":
            try:
                from plyer import notification
                notification.notify(title=title, message=message, timeout=5)
            except ImportError:
                subprocess.run(["powershell", "-Command", f"""
                    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
                    $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
                    $textNodes = $template.GetElementsByTagName('text')
                    $textNodes.Item(0).AppendChild($template.CreateTextNode('{title}')) > $null
                    $textNodes.Item(1).AppendChild($template.CreateTextNode('{message}')) > $null
                    $toast = [Windows.UI.Notifications.ToastNotification]::new($template)
                    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier().Show($toast)
                """], timeout=5)
        elif system == "Darwin":
            subprocess.run(["osascript", "-e", f'display notification "{message}" with title "{title}"'], timeout=5)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "run_command",
        "description": "Ejecuta un comando en la terminal del sistema. Útil para instalar paquetes, ejecutar scripts, manipular archivos, etc.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Comando a ejecutar"},
                "timeout": {"type": "integer", "description": "Timeout en segundos", "default": 30},
                "workdir": {"type": "string", "description": "Directorio de trabajo", "default": None}
            },
            "required": ["command"]
        },
        "handler": run_command
    },
    {
        "name": "system_info",
        "description": "Obtiene información del sistema: SO, CPU, memoria, disco.",
        "parameters": {
            "type": "object",
            "properties": {}
        },
        "handler": system_info
    },
    {
        "name": "list_processes",
        "description": "Lista los 50 procesos con más uso de CPU.",
        "parameters": {
            "type": "object",
            "properties": {}
        },
        "handler": list_processes
    },
    {
        "name": "notify",
        "description": "Muestra una notificación de escritorio.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Título de la notificación"},
                "message": {"type": "string", "description": "Mensaje de la notificación"}
            },
            "required": ["title", "message"]
        },
        "handler": notify
    }
]
