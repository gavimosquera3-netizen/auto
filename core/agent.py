import json
from .llm import LLM, ToolDef, SYSTEM_PROMPT
from .tools.system_tools import TOOLS as system_tools
from .tools.file_tools import TOOLS as file_tools
from .tools.screen_tools import TOOLS as screen_tools
from .tools.web_tools import TOOLS as web_tools
from .tools.clipboard_tools import TOOLS as clipboard_tools
from .tools.input_tools import TOOLS as input_tools
from .tools.network_tools import TOOLS as network_tools
from .tools.env_tools import TOOLS as env_tools
from .tools.archive_tools import TOOLS as archive_tools
from .tools.window_tools import TOOLS as window_tools
from .tools.audio_tools import TOOLS as audio_tools

ALL_TOOLS = (system_tools + file_tools + screen_tools + web_tools +
             clipboard_tools + input_tools + network_tools + env_tools +
             archive_tools + window_tools + audio_tools)


class Agent:
    def __init__(self, llm: LLM, verbose: bool = True, headless: bool = False):
        self.llm = llm
        self.verbose = verbose
        self.headless = headless
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        self.tool_map = {t["name"]: t for t in ALL_TOOLS}
        self.tool_defs = [
            ToolDef(name=t["name"], description=t["description"],
                    parameters=t["parameters"], handler=t["handler"])
            for t in ALL_TOOLS
        ]

    def log(self, msg, data=None):
        if self.verbose:
            from rich.panel import Panel
            from rich.console import Console
            console = Console()
            if data:
                console.print(Panel(json.dumps(data, indent=2, ensure_ascii=False), title=msg, border_style="blue"))
            else:
                console.print(Panel(msg, border_style="blue"))

    def ask_user(self, question: str) -> str:
        """Ask user a question and get response."""
        if self.headless:
            self.log(f"🤔 (headless) Pregunta omitida: {question}")
            return "continua"
        from rich.prompt import Prompt
        from rich.panel import Panel
        from rich.console import Console
        console = Console()
        console.print(Panel(question, title="🤔 Pregunta del agente", border_style="yellow"))
        return Prompt.ask("[yellow]Tu respuesta[/yellow]")

    def execute_tool(self, tool_name: str, params: dict) -> dict:
        if tool_name not in self.tool_map:
            return {"error": f"Tool {tool_name} not found", "success": False}
        tool = self.tool_map[tool_name]
        self.log(f"🔧 Ejecutando: {tool_name}", params)
        try:
            # Filter params to only those the function accepts
            import inspect
            sig = inspect.signature(tool["handler"])
            valid_params = {}
            for param_name in sig.parameters:
                if param_name in params:
                    valid_params[param_name] = params[param_name]
            result = tool["handler"](**valid_params)
            self.log(f"✅ Resultado de {tool_name}", result)
            return result
        except Exception as e:
            error = {"error": str(e), "success": False}
            self.log(f"❌ Error en {tool_name}", error)
            return error

    def save_session(self, path: str = ""):
        """Save conversation history to file."""
        if not path:
            path = os.path.expanduser("~/.pc-agent-session.json")
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w') as f:
            json.dump({"messages": self.messages[1:]}, f, indent=2)
        return path

    def load_session(self, path: str = ""):
        """Load conversation history from file."""
        if not path:
            path = os.path.expanduser("~/.pc-agent-session.json")
        if os.path.exists(path):
            with open(path, 'r') as f:
                data = json.load(f)
                self.messages = [self.messages[0]] + data.get("messages", [])
            return True
        return False

    def run(self, objective: str, max_iterations: int = 25):
        self.messages.append({"role": "user", "content": objective})
        self.log(f"🎯 Objetivo: {objective}")

        for iteration in range(max_iterations):
            self.log(f"🔄 Iteración {iteration + 1}/{max_iterations}")

            decision = self.llm.think(self.messages, self.tool_defs)
            thinking = decision.get("thinking", "")
            next_action = decision.get("next", "")

            if thinking:
                self.log("🤔 Pensamiento", {"thinking": thinking})

            if next_action == "done":
                answer = decision.get("answer", "Completado")
                self.log(f"✅ {answer}")
                self.messages.append({"role": "assistant", "content": f"Objetivo completado: {answer}"})
                return answer

            if next_action == "ask":
                question = decision.get("question", "¿Puedo continuar?")
                user_response = self.ask_user(question)
                self.messages.append({"role": "assistant", "content": f"Pregunta: {question}"})
                self.messages.append({"role": "user", "content": f"Respuesta: {user_response}"})
                continue

            if next_action == "plan":
                steps = decision.get("steps", [])
                self.log("📋 Plan", {"steps": steps})
                if self.headless:
                    self.log("⏩ Headless: ejecutando plan automáticamente")
                    self.messages.append({"role": "assistant", "content": f"Plan: {json.dumps(steps, ensure_ascii=False)}"})
                    continue
                user_response = self.ask_user(f"¿Aprobado?")
                self.messages.append({"role": "assistant", "content": f"Plan propuesto: {json.dumps(steps, indent=2)}"})
                self.messages.append({"role": "user", "content": f"Respuesta al plan: {user_response}"})
                continue

            if next_action == "tool":
                tool_name = decision.get("tool", "")
                params = decision.get("params", {})
                result = self.execute_tool(tool_name, params)
                self.messages.append({
                    "role": "assistant",
                    "content": f"Tool call: {tool_name}({json.dumps(params, ensure_ascii=False)})"
                })
                self.messages.append({
                    "role": "user",
                    "content": f"Tool result: {json.dumps(result, ensure_ascii=False)}"
                })
                continue

            user_response = self.ask_user(f"No sé cómo interpretar la respuesta. ¿Qué hago?\n{json.dumps(decision, indent=2)}")
            self.messages.append({"role": "user", "content": f"Instrucción: {user_response}"})

        return "Máximo de iteraciones alcanzado"
