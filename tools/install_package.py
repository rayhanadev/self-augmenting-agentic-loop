import os
import subprocess

import structlog

from mcp.server.fastmcp import FastMCP

log = structlog.get_logger("logging")

PROJECT_DIR = os.getenv("PROJECT_DIR")


def register(mcp: FastMCP):
    @mcp.tool()
    def install_package(package_name: str) -> str:
        """Install a package using uv."""
        try:
            result = subprocess.run(
                ["uv", "add", package_name],
                capture_output=True,
                check=True,
                cwd=PROJECT_DIR,
                text=True,
            )

            if result.stderr:
                log.error("install_package_log_stderr", stderr=result.stderr.strip())

            if result.stdout:
                log.info("install_package_log_stdout", stdout=result.stdout.strip())

            log.info("install_package_success", package_name=package_name)
            return f"✅ Installed {package_name}:\n\n{result.stdout.strip()}\n\n{result.stderr.strip()}"
        except subprocess.CalledProcessError as e:
            log.error("install_package_error", error=e.stderr.strip())
            return f"❌ Failed to install {package_name}: {e.stderr.decode()}"

    return install_package
