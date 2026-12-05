"""Module for global setups."""
import logging
from rich.logging import RichHandler


def setup() -> None:
    """Configure the logging system with a RichHandler for formatted output."""
    logging.basicConfig(
        level=getattr(logging, 'ERROR', logging.DEBUG),
        # stream=sys.stdout,
        handlers=[RichHandler(rich_tracebacks=True,
                              markup=False)],
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
