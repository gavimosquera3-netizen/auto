# 🦾 PC Agent - Controla tu PC con IA

**34 herramientas** para controlar tu sistema desde OpenCode o como agente autónomo.

## Instalación

```bash
bash install.sh
export OPENAI_API_KEY=sk-...  # o ANTHROPIC_API_KEY
```

## Modos de uso

### 1️⃣ Como MCP Server (para OpenCode)

```bash
# Enciende el server
pc-agent-mcp

# En opencode.json:
{
  "mcp": {
    "pc-agent": {
      "type": "local",
      "command": ["pc-agent-mcp"],
      "enabled": true
    }
  }
}
```

### 2️⃣ Como agente autónomo (headless)

```bash
pc-agent --goal "organiza mis descargas"
pc-agent --goal "busca información sobre X y guárdala en un archivo" --verbose
```

### 3️⃣ Como agente interactivo

```bash
pc-agent
# Escribe objetivos, el agente pregunta si tiene dudas
```

## Herramientas (34)

| Categoría | Herramientas |
|-----------|-------------|
| **Sistema** | run_command, system_info, list_processes, notify, os_info |
| **Archivos** | read_file, write_file, search_files, grep_files, list_directory |
| **Red** | ping, port_check, network_info, public_ip, web_fetch, web_search, browser_open |
| **Entorno** | get_env, set_env, list_env, current_time |
| **Archivos comprimidos** | compress, extract, download |
| **Pantalla** | screenshot |
| **Portapapeles** | clipboard_get, clipboard_set |
| **Teclado/Mouse** | keyboard_type, keyboard_hotkey, mouse_click |
| **Ventanas** | list_windows, active_window |
| **Audio** | tts, stt (requiere whisper) |
