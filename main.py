#!/usr/bin/env python3
import os
import sys
import json
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agent import Agent
from core.llm import OpenAILLM, AnthropicLLM


ZEN_URL = "https://opencode.ai/zen/v1"
ZEN_FREE_MODELS = {
    "minimax-m3-free": "MiniMax M3 Free",
    "deepseek-v4-flash-free": "DeepSeek V4 Flash Free",
    "qwen3.6-plus-free": "Qwen 3.6 Plus Free",
    "nemotron-3-super-free": "Nemotron 3 Super Free",
    "nemotron-3-ultra-free": "Nemotron 3 Ultra Free",
    "mimo-v2.5-free": "MiMo V2.5 Free",
    "big-pickle": "Big Pickle",
}
ZEN_DEFAULT = "minimax-m3-free"

GITHUB_MODELS_URL = "https://models.inference.ai.azure.com"
GITHUB_MODELS = {
    "gpt-4o": "gpt-4o",
    "gpt-4o-mini": "gpt-4o-mini",
    "claude-sonnet": "claude-sonnet-4-20250514",
    "claude-3.5-sonnet": "claude-3-5-sonnet-v2@20241030",
}


def create_llm(headless=False):
    zen_key = os.environ.get("ZEN_API_KEY") or os.environ.get("OPENCODE_ZEN_API_KEY")
    gh_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    provider = ("zen" if zen_key else
                "github" if gh_token else
                "openai" if os.environ.get("OPENAI_API_KEY") else
                "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else None)

    if not provider:
        if headless:
            raise ValueError("Necesitas configurar una API key:\n"
                             "  export ZEN_API_KEY=...            (OpenCode Zen - modelos gratis)\n"
                             "  export GITHUB_TOKEN=ghp_...       (GitHub Models)\n"
                             "  export OPENAI_API_KEY=sk-...      (OpenAI)\n"
                             "  export ANTHROPIC_API_KEY=...       (Anthropic)")

        console = Console()
        console.print("[yellow]No se encontró API key. Elige proveedor:[/yellow]")
        console.print("  1) OpenCode Zen  (modelos gratis, sacas key de https://opencode.ai/auth)")
        console.print("  2) GitHub Models  (ghp_... token, gratis con Copilot)")
        console.print("  3) OpenAI         (sk-...)")
        console.print("  4) Anthropic      (sk-ant-...)")
        console.print("  5) Ollama         (local, gratis)")
        choice = Prompt.ask("[cyan]Opción[/cyan]", choices=["1", "2", "3", "4", "5"], default="1")

        if choice == "5":
            base_url = Prompt.ask("[cyan]URL de Ollama[/cyan]", default="http://localhost:11434/v1")
            model = Prompt.ask("[cyan]Modelo[/cyan]", default="qwen2.5-coder:14b")
            return OpenAILLM(model=model, api_key="ollama", base_url=base_url)
        elif choice == "3":
            api_key = Prompt.ask("[cyan]OpenAI API Key[/cyan]", password=True)
            return OpenAILLM(api_key=api_key)
        elif choice == "4":
            api_key = Prompt.ask("[cyan]Anthropic API Key[/cyan]", password=True)
            return AnthropicLLM(api_key=api_key)
        elif choice == "2":
            token = Prompt.ask("[cyan]GitHub Token (ghp_...)[/cyan]", password=True)
            model_choice = Prompt.ask("[cyan]Modelo[/cyan]",
                                      choices=list(GITHUB_MODELS.keys()), default="gpt-4o")
            return OpenAILLM(model=GITHUB_MODELS[model_choice], api_key=token, base_url=GITHUB_MODELS_URL)
        else:
            key = Prompt.ask("[cyan]Zen API Key (de https://opencode.ai/auth)[/cyan]", password=True)
            model_choice = Prompt.ask("[cyan]Modelo gratis[/cyan]",
                                      choices=list(ZEN_FREE_MODELS.keys()), default=ZEN_DEFAULT)
            return OpenAILLM(model=model_choice, api_key=key, base_url=ZEN_URL)

    if provider == "zen":
        model = os.environ.get("ZEN_MODEL", ZEN_DEFAULT)
        return OpenAILLM(model=model, api_key=zen_key, base_url=ZEN_URL)
    elif provider == "github":
        model_env = os.environ.get("GITHUB_MODEL", "gpt-4o")
        return OpenAILLM(model=GITHUB_MODELS.get(model_env, model_env), api_key=gh_token, base_url=GITHUB_MODELS_URL)
    elif provider == "openai":
        base_url = os.environ.get("OPENAI_BASE_URL")
        model = os.environ.get("OPENAI_MODEL", "gpt-4o")
        return OpenAILLM(model=model, api_key=api_key, base_url=base_url)
    else:
        model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        return AnthropicLLM(model=model, api_key=api_key)


def run_headless(goal: str, verbose: bool = False):
    llm = create_llm(headless=True)
    agent = Agent(llm=llm, verbose=verbose, headless=True)
    result = agent.run(goal)
    print(result)
    return result


def run_interactive():
    console = Console()
    console.print(Panel.fit("""
    ╔══════════════════════════════════════╗
    ║     🤖 PC AGENT - Asistente Total    ║
    ║  Controla tu PC con IA Autónoma      ║
    ╚══════════════════════════════════════╝
    """, border_style="cyan"))

    llm = create_llm()
    agent = Agent(llm=llm, verbose=True, headless=False)

    console.print(Panel("""
    [bold]Comandos:[/bold]
    • Escribe tu objetivo
    • [red]:q[/red] para salir

    [bold]Ejemplos:[/bold]
    - "Organiza mi carpeta de Descargas"
    - "Busca info sobre X y guárdala en un archivo"
    - "¿Qué procesos consumen más memoria?"
    """, border_style="cyan", title="Instrucciones"))

    while True:
        try:
            objective = Prompt.ask("\n[bold green]🎯 Objetivo[/bold green]")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]👋[/yellow]")
            break

        if objective.lower() in (":q", ":quit", ":exit", "salir"):
            break
        if not objective.strip():
            continue

        try:
            result = agent.run(objective)
            console.print(Panel(f"[bold green]{result}[/bold green]", title="✅ Resultado", border_style="green"))
            agent.messages = agent.messages[:1]
        except KeyboardInterrupt:
            console.print("\n[yellow]⏹️[/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]❌ {e}[/red]")
            import traceback
            traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(description="PC Agent - Controla tu PC con IA")
    parser.add_argument("--goal", help="Objetivo en modo headless (para cron/automatización)")
    parser.add_argument("--verbose", action="store_true", help="Modo verbose")
    args = parser.parse_args()

    if args.goal:
        run_headless(args.goal, verbose=args.verbose)
    else:
        run_interactive()


if __name__ == "__main__":
    main()
