#!/bin/bash
# PC Agent - Instalación completa
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/venv"

echo "🚀 Instalando PC Agent - Controla tu PC con IA"
echo ""

# 1. Detectar Python
if command -v python3 &>/dev/null; then
    PY=python3
elif command -v python &>/dev/null; then
    PY=python
else
    echo "❌ Python no encontrado. Instálalo primero."
    exit 1
fi

echo "📦 Python: $($PY --version)"

# 2. Crear virtualenv si es posible
if $PY -m venv "$VENV" 2>/dev/null; then
    PIP="$VENV/bin/pip"
    echo "✅ Virtualenv creado"
else
    PIP="pip3"
    echo "⚠️  No se pudo crear virtualenv, usando pip del sistema"
fi

# 3. Instalar dependencias
echo "📥 Instalando dependencias..."
$PIP install --quiet --upgrade pip 2>/dev/null || true
$PIP install mss Pillow requests psutil pyperclip rich mcp openai anthropic 2>/dev/null

# 4. Crear script ejecutable
BIN="$HOME/.local/bin"
mkdir -p "$BIN"

if [ -f "$VENV/bin/python" ]; then
    cat > "$BIN/pc-agent" << EOF
#!/bin/bash
exec "$VENV/bin/python" "$DIR/main.py" "\$@"
EOF
else
    cat > "$BIN/pc-agent" << EOF
#!/bin/bash
exec $PY "$DIR/main.py" "\$@"
EOF
fi

chmod +x "$BIN/pc-agent"

# 5. Crear script para MCP server
cat > "$BIN/pc-agent-mcp" << EOF
#!/bin/bash
exec $PY "$DIR/mcp_server.py" "\$@"
EOF
chmod +x "$BIN/pc-agent-mcp"

echo ""
echo "✅ Instalación completa!"
echo ""
echo "📌 Comandos disponibles:"
echo "   pc-agent                  → Modo interactivo"
echo "   pc-agent --goal '...'     → Modo headless"
echo "   pc-agent-mcp              → MCP server (para OpenCode)"
echo ""
echo "📌 Configuración para OpenCode (opencode.json):"
echo '  {'
echo '    "mcp": {'
echo '      "pc-agent": {'
echo '        "type": "local",'
echo '        "command": ["pc-agent-mcp"],'
echo '        "enabled": true'
echo '      }'
echo '    }'
echo '  }'
echo ""
echo "📌 Variables de entorno necesarias:"
echo "   export OPENAI_API_KEY=sk-..."
echo "   # o"
echo "   export ANTHROPIC_API_KEY=sk-..."
