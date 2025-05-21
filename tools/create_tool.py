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
    def create_tool(filename: str, content: str) -> str:
        """Write a new Python tool file in the tools directory."""
        if not filename.endswith(".py"):
            filename += ".py"
        path = os.path.join(TOOLS_PATH, filename)

        try:
            with open(path, "w") as f:
                f.write(content)

            log.info("tool_create_success", filename=filename, content=content)
            return f"✅ Tool {filename} written successfully."
        except Exception as e:
            log.error("tool_create_error", filename=filename, error=str(e))
            return f"❌ Failed to write tool: {str(e)}"

    return create_tool
