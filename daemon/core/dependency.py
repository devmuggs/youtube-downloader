import shutil

from .logger import logger


class Dependency:
    """Class to verify system dependencies."""

    @staticmethod
    def verify(dependency_name: str, install_instructions: str) -> None:
        """Verify if a dependency is installed, log a warning if not."""
        if not shutil.which(dependency_name):
            logger.warning(
                f"{dependency_name} not found. Install it for better functionality: {install_instructions}"
            )
