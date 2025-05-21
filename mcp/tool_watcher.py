import os
import threading

import structlog
from tool_loader import load_tools
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

log = structlog.get_logger("logging")

PROJECT_DIR = os.getenv(
    "PROJECT_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
TOOLS_PATH = os.path.join(PROJECT_DIR, "tools")


class ToolReloader(FileSystemEventHandler):
    def __init__(self, mcp):
        self.mcp = mcp

    def on_modified(self, event):
        if event.is_directory:
            return

        path = str(event.src_path)

        if path.endswith(".py"):
            log.info("detected_tool_change", path=path.replace(TOOLS_PATH, ""))
            load_tools(self.mcp)


def watch_tools(mcp):
    event_handler = ToolReloader(mcp)
    observer = Observer()
    observer.schedule(
        event_handler,
        path=os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"
        ),
        recursive=False,
    )
    observer_thread = threading.Thread(target=observer.start)
    observer_thread.daemon = True
    observer_thread.start()
    log.info("watching_tool_files")
