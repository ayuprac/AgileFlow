
import logging
import sys


def setup_logging(service_name: str):
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            f"{service_name} | %(name)s | %(message)s"
        ),
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True
    )
