#!/usr/bin/env python3
"""MCP Server - PC Agent tools for OpenCode integration."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
import mcp.server.stdio

from core.tools.system_tools import TOOLS as system_tools
from core.tools.file_tools import TOOLS as file_tools
from core.tools.screen_tools import TOOLS as screen_tools
from core.tools.web_tools import TOOLS as web_tools
from core.tools.clipboard_tools import TOOLS as clipboard_tools
from core.tools.input_tools import TOOLS as input_tools
from core.tools.network_tools import TOOLS as network_tools
from core.tools.env_tools import TOOLS as env_tools
from core.tools.archive_tools import TOOLS as archive_tools
from core.tools.window_tools import TOOLS as window_tools
from core.tools.audio_tools import TOOLS as audio_tools

ALL_TOOLS = (system_tools + file_tools + screen_tools + web_tools +
             clipboard_tools + input_tools + network_tools + env_tools +
             archive_tools + window_tools + audio_tools)
tool_map = {t["name"]: t for t in ALL_TOOLS}

server = Server("pc-agent")


def convert_to_mcp_tool(t: dict) -> Tool:
    import json
    return Tool(
        name=t["name"],
        description=t["description"],
        inputSchema={
            "type": t["parameters"].get("type", "object"),
            "properties": t["parameters"].get("properties", {}),
            "required": t["parameters"].get("required", [])
        }
    )


@server.list_tools()
async def handle_list_tools():
    return [convert_to_mcp_tool(t) for t in ALL_TOOLS]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None):
    if name not in tool_map:
        raise ValueError(f"Tool not found: {name}")

    tool = tool_map[name]
    params = arguments or {}

    import inspect
    sig = inspect.signature(tool["handler"])
    valid_params = {}
    for param_name in sig.parameters:
        if param_name in params:
            valid_params[param_name] = params[param_name]

    try:
        result = tool["handler"](**valid_params)
        if isinstance(result, dict):
            if "base64" in result and result.get("success"):
                import base64 as b64mod
                img_bytes = b64mod.b64decode(result["base64"])
                import json as jmod
                return [ImageContent(type="image", data=jmod.dumps({"base64": result["base64"], "format": "png"}), mimeType="image/png")]
            text = "\n".join(f"{k}: {v}" for k, v in result.items())
            return [TextContent(type="text", text=text)]
        if isinstance(result, list):
            text = "\n".join(str(item) for item in result)
            return [TextContent(type="text", text=text)]
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        import traceback
        return [TextContent(type="text", text=f"Error: {e}\n{traceback.format_exc()}")]


async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="pc-agent",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
