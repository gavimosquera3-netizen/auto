---
name: pc-agent
description: >
  MCP server with 34 tools for total PC control: system commands, file operations, screen capture,
  web search/fetch, clipboard, keyboard/mouse automation, network tools, environment variables,
  archives, window management, audio (TTS/STT). Use when user asks to control their computer,
  automate tasks, manage files, or execute system operations.
---

# PC Agent - Control Total del PC

When the user asks for PC automation, system control, file management, or any task
that requires interacting with the operating system beyond code editing, use the
`pc-agent` MCP tools.

## Available Tools

### System (4 tools)
- `run_command` - Execute any command in bash/cmd
- `system_info` - OS, CPU, memory, disk info
- `list_processes` - Running processes sorted by CPU
- `notify` - Desktop notification

### Files (5 tools)
- `read_file` - Read file contents
- `write_file` - Write/create files
- `search_files` - Find files by glob pattern
- `grep_files` - Search text in files
- `list_directory` - List directory contents

### Web (3 tools)
- `web_fetch` - Get content from URL
- `web_search` - Search the web
- `browser_open` - Open URL in default browser

### Network (4 tools)
- `ping` - Ping a host
- `port_check` - Check if port is open
- `network_info` - Network interfaces
- `public_ip` - Get public IP

### Input/Output (5 tools)
- `clipboard_get/set` - Clipboard read/write
- `keyboard_type` - Type text
- `keyboard_hotkey` - Press key combination
- `mouse_click` - Click at coordinates

### Archive (3 tools)
- `compress` - Create zip/tar
- `extract` - Extract archives
- `download` - Download from URL

### Environment (5 tools)
- `get_env` / `set_env` / `list_env` - Environment variables
- `current_time` - Date and time
- `os_info` - Detailed OS info

### Windows (2 tools)
- `list_windows` - Open windows
- `active_window` - Active window title

### Screen (1 tool)
- `screenshot` - Take screenshot (returns base64)

## Usage Guidelines

For automation tasks, plan the steps first using tools in sequence:
1. First inspect the current state (list_directory, system_info, etc.)
2. Then plan the actions
3. Execute step by step
4. Verify results
