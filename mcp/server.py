import hashlib
import json
import os

import uvloop
from dotenv import load_dotenv
from starlette.requests import Request
from starlette.responses import Response
from tool_loader import load_tools
from tool_watcher import watch_tools

from mcp.server.fastmcp import FastMCP
from utils.logger import configure_logging

load_dotenv()
configure_logging()


mcp = FastMCP("AugmentingToolServer")

load_tools(mcp)
watch_tools(mcp)

TOOLS_PACKAGE = "tools"
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_PATH = os.path.join(BASE_DIR, TOOLS_PACKAGE)


@mcp.custom_route("/update_check", methods=["GET"])
async def tools_hash_handler(request: Request) -> Response:
    tools_list = await mcp.list_tools()

    tools = [{"name": tool.name, "source": None} for tool in tools_list]

    for tool in tools:
        path = os.path.join(TOOLS_PATH, f"{tool['name']}.py")
        with open(path, "r") as f:
            source_file = f.read()
            tool["source"] = source_file

    hash = hashlib.sha256(str(tools).encode()).hexdigest()
    return Response(
        content=json.dumps(
            {
                "hash": hash,
                "count": len(tools),
                "force_reload": False,
            }
        ),
        media_type="application/json",
        headers={"Cache-Control": "no-store"},
        status_code=200,
    )


if __name__ == "__main__":
    uvloop.install()
    app = mcp.run(transport="sse")
