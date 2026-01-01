import logging

log_level = logging.INFO
log_location = "daemon.log"

logging.basicConfig(
    level=log_level,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(log_location), logging.StreamHandler()],
)


logger = logging.getLogger(__name__)
