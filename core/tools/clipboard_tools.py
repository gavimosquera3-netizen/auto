import platform


def clipboard_get() -> dict:
    """Get text from clipboard."""
    try:
        import pyperclip
        return {"success": True, "content": pyperclip.paste()}
    except Exception as e:
        return {"success": False, "error": str(e)}


def clipboard_set(text: str) -> dict:
    """Set text to clipboard."""
    try:
        import pyperclip
        pyperclip.copy(text)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "clipboard_get",
        "description": "Obtiene el texto actual del portapapeles.",
        "parameters": {"type": "object", "properties": {}},
        "handler": clipboard_get
    },
    {
        "name": "clipboard_set",
        "description": "Establece texto en el portapapeles.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Texto a copiar al portapapeles"}
            },
            "required": ["text"]
        },
        "handler": clipboard_set
    }
]
