import os
import shutil
import glob as glob_module
from pathlib import Path


def read_file(path: str, offset: int = 0, limit: int = 100) -> dict:
    """Read a file from the filesystem."""
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            if offset > 0:
                for _ in range(offset):
                    next(f)
            content = []
            for i, line in enumerate(f):
                if i >= limit:
                    break
                content.append(line)
        return {"content": "".join(content), "total_lines": sum(1 for _ in open(path, 'rb')), "success": True}
    except Exception as e:
        return {"error": str(e), "success": False}


def write_file(path: str, content: str) -> dict:
    """Write content to a file."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "path": os.path.abspath(path)}
    except Exception as e:
        return {"error": str(e), "success": False}


def search_files(pattern: str, path: str = ".") -> list[str]:
    """Search for files matching a glob pattern."""
    try:
        return glob_module.glob(os.path.join(path, pattern), recursive=True)
    except Exception as e:
        return [f"Error: {e}"]


def grep_files(pattern: str, path: str = ".", include: str = "*") -> list[str]:
    """Search for text in files using regex."""
    import re
    results = []
    try:
        for file_path in glob_module.glob(os.path.join(path, "**", include), recursive=True):
            if os.path.isfile(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                        for i, line in enumerate(f, 1):
                            if re.search(pattern, line):
                                results.append(f"{file_path}:{i}: {line.rstrip()[:200]}")
                except Exception:
                    pass
        return results[:100]
    except Exception as e:
        return [f"Error: {e}"]


def list_directory(path: str = ".") -> list[dict]:
    """List contents of a directory."""
    try:
        entries = []
        for entry in sorted(os.listdir(path)):
            full = os.path.join(path, entry)
            entries.append({
                "name": entry,
                "type": "directory" if os.path.isdir(full) else "file",
                "size": os.path.getsize(full) if os.path.isfile(full) else 0
            })
        return entries
    except Exception as e:
        return [{"error": str(e)}]


TOOLS = [
    {
        "name": "read_file",
        "description": "Lee un archivo del sistema. Útil para inspeccionar código, configuraciones, logs, etc.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Ruta del archivo"},
                "offset": {"type": "integer", "description": "Línea inicial (0-indexed)", "default": 0},
                "limit": {"type": "integer", "description": "Máximo de líneas a leer", "default": 100}
            },
            "required": ["path"]
        },
        "handler": read_file
    },
    {
        "name": "write_file",
        "description": "Escribe contenido en un archivo. Crea directorios si no existen.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Ruta del archivo"},
                "content": {"type": "string", "description": "Contenido a escribir"}
            },
            "required": ["path", "content"]
        },
        "handler": write_file
    },
    {
        "name": "search_files",
        "description": "Busca archivos por patrón glob (ej: **/*.py, **/*.txt).",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Patrón glob"},
                "path": {"type": "string", "description": "Directorio raíz", "default": "."}
            },
            "required": ["pattern"]
        },
        "handler": search_files
    },
    {
        "name": "grep_files",
        "description": "Busca texto dentro de archivos usando regex.",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Patrón regex a buscar"},
                "path": {"type": "string", "description": "Directorio raíz", "default": "."},
                "include": {"type": "string", "description": "Glob de inclusión (ej: *.py)", "default": "*"}
            },
            "required": ["pattern"]
        },
        "handler": grep_files
    },
    {
        "name": "list_directory",
        "description": "Lista el contenido de un directorio.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Ruta del directorio", "default": "."}
            },
            "required": []
        },
        "handler": list_directory
    }
]
