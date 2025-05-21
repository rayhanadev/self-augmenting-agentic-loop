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
    def read_tool(filename: str) -> str:
        """Read and return the contents of a tool."""
        path = os.path.join(PROJECT_DIR, filename)
        try:
            with open(path, "r") as f:
                content = f.read()
                log.info("tool_read_success", filename=filename, content=content)
                return content
        except Exception as e:
            log.error("tool_read_error", filename=filename, error=str(e))
            return f"❌ Error reading file: {str(e)}"

    return read_tool
