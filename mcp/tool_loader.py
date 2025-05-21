import importlib
import os
import pkgutil

import structlog

from mcp.server.fastmcp import FastMCP

log = structlog.get_logger("logging")

TOOLS_PACKAGE = "tools"
PROJECT_DIR = os.getenv(
    "PROJECT_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
TOOLS_PATH = os.path.join(PROJECT_DIR, TOOLS_PACKAGE)


def load_tools(mcp: FastMCP):
    mcp._tool_manager._tools.clear()

    for _, module_name, ispkg in pkgutil.iter_modules([TOOLS_PATH]):
        if ispkg or module_name.startswith("_"):
            continue

        full_module_name = f"{TOOLS_PACKAGE}.{module_name}"
        try:
            module = importlib.import_module(full_module_name)
            importlib.reload(module)
            if hasattr(module, "register"):
                log.info("registering_tool", module=module_name)
                module.register(mcp)
        except Exception as e:
            log.warning("failed_tool_import", module=full_module_name, error=str(e))
            continue
