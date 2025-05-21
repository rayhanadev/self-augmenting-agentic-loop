import logging
import sys

import structlog


class NamespaceOnlyFilter(logging.Filter):
    def __init__(self, namespace: str):
        self.namespace = namespace

    def filter(self, record: logging.LogRecord) -> bool:
        return record.name.startswith(self.namespace)


def configure_logging(level=logging.INFO):
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setLevel(level)

    file_handler = logging.FileHandler("server.log")
    file_handler.setLevel(level)
    # file_handler.addFilter(NamespaceOnlyFilter("logging"))

    logging.basicConfig(
        format="%(message)s",
        handlers=[
            stdout_handler,
            file_handler,
        ],
        level=level,
    )

    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.stdlib.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=True,
    )
