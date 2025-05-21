import os

import structlog

from mcp.server.fastmcp import FastMCP

log = structlog.get_logger("logging")

PROJECT_DIR = os.getenv(
    "PROJECT_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
TOOLS_PATH = os.path.join(PROJECT_DIR, "tools")


def register(mcp: FastMCP):
    @mcp.tool()
    def delete_tool(filename: str) -> str:
        """Delete a tool from the tools directory."""
        path = os.path.join(TOOLS_PATH, filename)

        if os.path.exists(path):
            os.remove(path)
            log.info("tool_delete_success", filename=filename)
            return f"🗑️ Deleted {filename}"

        log.error("tool_delete_not_found", filename=filename)
        return f"❌ File not found: {filename}"

    return delete_tool
