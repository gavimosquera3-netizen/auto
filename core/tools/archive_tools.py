import os
import zipfile
import tarfile
import shutil


def compress(path: str, output: str = "", format: str = "zip") -> dict:
    """Compress a file or directory into an archive."""
    try:
        if not output:
            base = os.path.basename(path.rstrip("/\\"))
            output = f"{base}.{format}"
        if format == "zip":
            shutil.make_archive(output.replace(".zip", ""), "zip", os.path.dirname(path), os.path.basename(path))
        elif format == "tar":
            shutil.make_archive(output.replace(".tar", ""), "tar", os.path.dirname(path), os.path.basename(path))
        elif format == "gztar":
            shutil.make_archive(output.replace(".tar.gz", "").replace(".tgz", ""), "gztar", os.path.dirname(path), os.path.basename(path))
        else:
            return {"success": False, "error": f"Formato no soportado: {format}"}
        return {"success": True, "output": os.path.abspath(output), "format": format}
    except Exception as e:
        return {"success": False, "error": str(e)}


def extract(archive: str, output: str = "") -> dict:
    """Extract an archive file."""
    try:
        if not output:
            output = os.path.splitext(os.path.basename(archive))[0]
        os.makedirs(output, exist_ok=True)
        if archive.endswith(".zip"):
            with zipfile.ZipFile(archive, 'r') as z:
                z.extractall(output)
        elif archive.endswith((".tar.gz", ".tgz")):
            with tarfile.open(archive, 'r:gz') as t:
                t.extractall(output)
        elif archive.endswith(".tar"):
            with tarfile.open(archive, 'r:') as t:
                t.extractall(output)
        elif archive.endswith(".tar.bz2"):
            with tarfile.open(archive, 'r:bz2') as t:
                t.extractall(output)
        else:
            return {"success": False, "error": f"Formato no soportado: {archive}"}
        return {"success": True, "output": os.path.abspath(output)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def download(url: str, output: str = "") -> dict:
    """Download a file from URL."""
    try:
        import requests
        if not output:
            output = url.split("/")[-1] or "downloaded_file"
        resp = requests.get(url, stream=True, timeout=60)
        resp.raise_for_status()
        with open(output, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return {"success": True, "path": os.path.abspath(output), "size": os.path.getsize(output)}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "compress",
        "description": "Comprime un archivo o directorio en un archivo zip, tar o tar.gz.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Archivo o directorio a comprimir"},
                "output": {"type": "string", "description": "Nombre del archivo de salida (opcional)", "default": ""},
                "format": {"type": "string", "description": "Formato: zip, tar, gztar", "default": "zip"}
            },
            "required": ["path"]
        },
        "handler": compress
    },
    {
        "name": "extract",
        "description": "Extrae un archivo zip, tar, tar.gz o tar.bz2.",
        "parameters": {
            "type": "object",
            "properties": {
                "archive": {"type": "string", "description": "Ruta del archivo comprimido"},
                "output": {"type": "string", "description": "Directorio de salida (opcional)", "default": ""}
            },
            "required": ["archive"]
        },
        "handler": extract
    },
    {
        "name": "download",
        "description": "Descarga un archivo desde una URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL del archivo a descargar"},
                "output": {"type": "string", "description": "Nombre del archivo destino (opcional)", "default": ""}
            },
            "required": ["url"]
        },
        "handler": download
    }
]
