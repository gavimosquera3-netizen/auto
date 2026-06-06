import requests
import json


def web_fetch(url: str, format: str = "text") -> dict:
    """Fetch content from a URL."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        return {
            "success": True,
            "content": resp.text[:10000],
            "status_code": resp.status_code,
            "content_type": resp.headers.get("content-type", "")
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def web_search(query: str, num_results: int = 5) -> dict:
    """Search the web using a query."""
    try:
        resp = requests.get(
            f"https://api.duckduckgo.com/?q={query}&format=json",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        data = resp.json()
        results = []
        if "AbstractText" in data and data["AbstractText"]:
            results.append({"title": "Abstract", "snippet": data["AbstractText"], "url": data.get("AbstractURL", "")})
        if "RelatedTopics" in data:
            for topic in data["RelatedTopics"][:num_results]:
                if isinstance(topic, dict) and "Text" in topic:
                    results.append({"title": topic.get("Text", "").split(" - ")[0], "snippet": topic.get("Text", ""), "url": topic.get("FirstURL", "")})
        return {"success": True, "results": results}
    except Exception as e:
        return {"success": False, "error": str(e)}


def browser_open(url: str) -> dict:
    """Open a URL in the default browser."""
    try:
        import webbrowser
        webbrowser.open(url)
        return {"success": True, "url": url}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "browser_open",
        "description": "Abre una URL en el navegador predeterminado.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL a abrir"}
            },
            "required": ["url"]
        },
        "handler": browser_open
    },
    {
        "name": "web_fetch",
        "description": "Obtiene el contenido de una URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL a fetch"},
                "format": {"type": "string", "description": "Formato: text o markdown", "default": "text"}
            },
            "required": ["url"]
        },
        "handler": web_fetch
    },
    {
        "name": "web_search",
        "description": "Busca información en la web. Devuelve títulos, snippets y URLs.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Término de búsqueda"},
                "num_results": {"type": "integer", "description": "Número de resultados", "default": 5}
            },
            "required": ["query"]
        },
        "handler": web_search
    }
]
