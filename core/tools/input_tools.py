import time
import platform


def keyboard_type(text: str, delay: float = 0.01) -> dict:
    """Simulate keyboard typing."""
    try:
        try:
            from pynput.keyboard import Controller, Key
        except ImportError:
            return {"success": False, "error": "pynput no instalado. pip install pynput"}

        keyboard = Controller()
        time.sleep(0.5)
        for char in text:
            keyboard.type(char)
            time.sleep(delay)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def keyboard_hotkey(*keys: str) -> dict:
    """Simulate keyboard hotkey combination. Ej: keyboard_hotkey('ctrl', 'c')"""
    try:
        try:
            from pynput.keyboard import Controller, Key
        except ImportError:
            return {"success": False, "error": "pynput no instalado"}

        keyboard = Controller()
        key_map = {
            'ctrl': Key.ctrl, 'ctrl_l': Key.ctrl_l, 'ctrl_r': Key.ctrl_r,
            'alt': Key.alt, 'alt_l': Key.alt_l, 'alt_r': Key.alt_r,
            'shift': Key.shift, 'shift_l': Key.shift_l, 'shift_r': Key.shift_r,
            'cmd': Key.cmd, 'cmd_l': Key.cmd_l, 'cmd_r': Key.cmd_r,
            'enter': Key.enter, 'tab': Key.tab, 'space': Key.space,
            'esc': Key.esc, 'backspace': Key.backspace, 'delete': Key.delete,
            'up': Key.up, 'down': Key.down, 'left': Key.left, 'right': Key.right,
            'f1': Key.f1, 'f2': Key.f2, 'f3': Key.f3, 'f4': Key.f4,
            'f5': Key.f5, 'f6': Key.f6, 'f7': Key.f7, 'f8': Key.f8,
            'f9': Key.f9, 'f10': Key.f10, 'f11': Key.f11, 'f12': Key.f12,
        }
        k = [key_map.get(k.lower(), k) for k in keys]
        for key in k:
            keyboard.press(key)
        time.sleep(0.1)
        for key in k:
            keyboard.release(key)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def mouse_click(x: int, y: int, button: str = "left") -> dict:
    """Click at screen coordinates."""
    try:
        try:
            from pynput.mouse import Controller, Button
        except ImportError:
            return {"success": False, "error": "pynput no instalado"}

        mouse = Controller()
        mouse.position = (x, y)
        btn = Button.left if button == "left" else Button.right if button == "right" else Button.middle
        mouse.click(btn)
        return {"success": True, "x": x, "y": y}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "keyboard_type",
        "description": "Escribe texto como si fuera un teclado.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Texto a escribir"},
                "delay": {"type": "number", "description": "Delay entre teclas en segundos", "default": 0.01}
            },
            "required": ["text"]
        },
        "handler": keyboard_type
    },
    {
        "name": "keyboard_hotkey",
        "description": "Presiona combinación de teclas. Ej: ['ctrl', 'c'] para copiar.",
        "parameters": {
            "type": "object",
            "properties": {
                "keys": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Lista de teclas: ctrl, alt, shift, cmd, enter, tab, etc."
                }
            },
            "required": ["keys"]
        },
        "handler": keyboard_hotkey
    },
    {
        "name": "mouse_click",
        "description": "Hace clic en coordenadas específicas de la pantalla.",
        "parameters": {
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Coordenada X"},
                "y": {"type": "integer", "description": "Coordenada Y"},
                "button": {"type": "string", "description": "Boton: left, right, middle", "default": "left"}
            },
            "required": ["x", "y"]
        },
        "handler": mouse_click
    }
]
