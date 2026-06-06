import os
import base64
from io import BytesIO


def screenshot() -> dict:
    """Take a screenshot of the primary monitor."""
    try:
        import mss
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            img = sct.grab(monitor)
            from PIL import Image
            pil_img = Image.frombytes("RGB", img.size, img.rgb)
            buffer = BytesIO()
            pil_img.save(buffer, format="PNG")
            buffer.seek(0)
            b64 = base64.b64encode(buffer.read()).decode()
            return {
                "success": True,
                "width": img.size[0],
                "height": img.size[1],
                "base64": b64
            }
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "screenshot",
        "description": "Toma una captura de pantalla del monitor principal. Devuelve la imagen en base64.",
        "parameters": {
            "type": "object",
            "properties": {}
        },
        "handler": screenshot
    }
]
