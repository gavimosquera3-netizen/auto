import os
import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable


def extract_json(text: str) -> dict | None:
    """Strip think tags and extract JSON from model response."""
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL).strip()

    # Try full JSON parse
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:].strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find {...} block
    m = re.search(r'\{[^{}]*\}', text, re.DOTALL)
    if m:
        try:
            return json.loads(m.group())
        except json.JSONDecodeError:
            pass

    return None


@dataclass
class ToolDef:
    name: str
    description: str
    parameters: dict
    handler: Callable

SYSTEM_PROMPT = """Eres un agente autónomo con control total del sistema.
Recibes un objetivo y debes seguir este ciclo:
1. RAZONAR: Analiza el objetivo y el contexto
2. PLANIFICAR: Decide los pasos necesarios
3. ACTUAR: Usa las herramientas disponibles
4. EVALUAR: Revisa si el resultado es correcto
5. SI TIENES DUDAS, PREGUNTA al usuario antes de actuar

REGLAS:
- No tienes visión. No puedes ver pantallas, imágenes ni videos.
- Puedes usar list_directory, read_file, run_command para obtener info del sistema.
- Puedes usar web_search, web_fetch para obtener info de internet.
- Para tareas que requieran ver algo, describe lo que harías y pregunta al usuario.
- Si no estás seguro de algo, pregunta. No asumas.

Siempre responde ÚNICAMENTE con JSON, sin markdown, sin etiquetas, solo el JSON:
{
  "thinking": "tu razonamiento interno aquí",
  "next": "tool" | "ask" | "done" | "plan",
  "tool": "nombre_de_herramienta" (si next=tool),
  "params": { ... } (parámetros para la herramienta),
  "question": "pregunta al usuario" (si next=ask),
  "answer": "respuesta final" (si next=done),
  "steps": [pasos del plan] (si next=plan)
}

HERRAMIENTAS DISPONIBLES:
- run_command: ejecuta comandos en bash/cmd
- system_info: información del sistema
- list_processes: procesos en ejecución
- read_file: leer archivos
- write_file: escribir archivos
- search_files: buscar archivos por patrón
- grep_files: buscar texto en archivos
- list_directory: listar directorios
- web_fetch: obtener contenido de URL
- web_search: buscar en internet
- clipboard_set/get: portapapeles
- compress/extract/download: archivos comprimidos
- notify: mostrar notificación
- current_time/os_info: info del sistema
- ping/network_info/public_ip: red"""


class LLM(ABC):
    @abstractmethod
    def think(self, messages: list[dict], tools: list[ToolDef]) -> dict:
        ...


class OpenAILLM(LLM):
    def __init__(self, model="gpt-4o", api_key=None, base_url=None):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"), base_url=base_url)
        self.model = model

    def think(self, messages, tools):
        tools_json = [{
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters
            }
        } for t in tools]

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools_json,
            tool_choice="auto",
            temperature=0.1
        )
        msg = resp.choices[0].message

        if msg.tool_calls:
            tc = msg.tool_calls[0]
            return {
                "thinking": msg.content or "",
                "next": "tool",
                "tool": tc.function.name,
                "params": json.loads(tc.function.arguments)
            }

        # Try to parse JSON from content
        content = msg.content or ""
        parsed = extract_json(content)
        if parsed:
            parsed["thinking"] = parsed.get("thinking", content[:200])
            return parsed
        return {"thinking": content[:500], "next": "ask", "question": content[:500]}


class AnthropicLLM(LLM):
    def __init__(self, model="claude-sonnet-4-20250514", api_key=None):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.model = model

    def think(self, messages, tools):
        tools_json = [{
            "name": t.name,
            "description": t.description,
            "input_schema": t.parameters
        } for t in tools]

        system = messages[0]["content"] if messages[0]["role"] == "system" else SYSTEM_PROMPT
        msgs = [m for m in messages if m["role"] != "system"]

        resp = self.client.messages.create(
            model=self.model,
            system=system,
            messages=msgs,
            tools=tools_json,
            max_tokens=4096,
            temperature=0.1
        )

        for block in resp.content:
            if block.type == "tool_use":
                return {
                    "thinking": "",
                    "next": "tool",
                    "tool": block.name,
                    "params": block.input
                }
            if block.type == "text":
                content = block.text or ""
                parsed = extract_json(content)
                if parsed:
                    parsed["thinking"] = parsed.get("thinking", content[:200])
                    return parsed
                return {"thinking": content[:500], "next": "ask", "question": content[:500]}

        return {"thinking": "No response", "next": "done", "answer": "No response"}
