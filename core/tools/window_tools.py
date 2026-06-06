import subprocess
import platform
import re


def list_windows() -> list[dict]:
    """List open windows with titles."""
    system = platform.system()
    windows = []

    try:
        if system == "Linux":
            result = subprocess.run(
                ["wmctrl", "-l"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                for line in result.stdout.strip().split("\n"):
                    if line:
                        parts = line.split(None, 3)
                        if len(parts) >= 4:
                            windows.append({"id": parts[0], "desktop": parts[1], "pid": parts[2], "title": parts[3]})
                        elif len(parts) >= 1:
                            windows.append({"id": parts[0], "title": line})
            else:
                # fallback: use xdotool or xprop
                result2 = subprocess.run(["xdotool", "getactivewindow", "getwindowname"], capture_output=True, text=True, timeout=3)
                if result2.returncode == 0:
                    windows.append({"title": result2.stdout.strip()})

        elif system == "Windows":
            result = subprocess.run(
                ["powershell", "-Command", "Get-Process | Where-Object {$_.MainWindowTitle} | Select-Object Id, ProcessName, MainWindowTitle | ConvertTo-Json"],
                capture_output=True, text=True, timeout=10
            )
            if result.stdout.strip():
                import json
                try:
                    data = json.loads(result.stdout)
                    if isinstance(data, list):
                        for w in data:
                            windows.append({"pid": w.get("Id"), "name": w.get("ProcessName"), "title": w.get("MainWindowTitle")})
                    elif isinstance(data, dict):
                        windows.append({"pid": data.get("Id"), "name": data.get("ProcessName"), "title": data.get("MainWindowTitle")})
                except json.JSONDecodeError:
                    pass

        elif system == "Darwin":
            result = subprocess.run(
                ["osascript", "-e", 'tell application "System Events" to get name of every process whose visible is true'],
                capture_output=True, text=True, timeout=5
            )
            if result.stdout.strip():
                names = result.stdout.strip().split(", ")
                for name in names:
                    windows.append({"name": name.strip()})

        return windows if windows else [{"info": f"No se pudo listar ventanas en {system}"}]

    except Exception as e:
        return [{"error": str(e)}]


def active_window() -> dict:
    """Get the active/focused window title."""
    system = platform.system()
    try:
        if system == "Linux":
            result = subprocess.run(["xdotool", "getactivewindow", "getwindowname"], capture_output=True, text=True, timeout=3)
            if result.returncode == 0:
                return {"title": result.stdout.strip()}
            result = subprocess.run(["xprop", "-id", subprocess.run(["xdotool", "getactivewindow"], capture_output=True, text=True, timeout=2).stdout.strip(), "WM_NAME"], capture_output=True, text=True, timeout=3)
            return {"title": result.stdout.strip() if result.stdout else "unknown"}
        elif system == "Windows":
            result = subprocess.run(
                ["powershell", "-Command", "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Form]::ActiveForm.Text"],
                capture_output=True, text=True, timeout=5
            )
            return {"title": result.stdout.strip() or "unknown"}
        elif system == "Darwin":
            result = subprocess.run(
                ["osascript", "-e", 'tell application "System Events" to get name of first process whose frontmost is true'],
                capture_output=True, text=True, timeout=5
            )
            return {"title": result.stdout.strip() or "unknown"}
        return {"title": "unknown"}
    except Exception as e:
        return {"title": "unknown", "error": str(e)}


TOOLS = [
    {
        "name": "list_windows",
        "description": "Lista las ventanas abiertas con sus títulos. Linux requiere wmctrl o xdotool.",
        "parameters": {"type": "object", "properties": {}},
        "handler": list_windows
    },
    {
        "name": "active_window",
        "description": "Obtiene el título de la ventana activa/frontal.",
        "parameters": {"type": "object", "properties": {}},
        "handler": active_window
    }
]
