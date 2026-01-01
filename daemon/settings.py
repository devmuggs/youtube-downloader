"""
Configuration settings for YouTube Downloader
"""

from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
DOWNLOAD_DIR = BASE_DIR / "downloads"
LOG_DIR = BASE_DIR / "logs"
CONFIG_DIR = BASE_DIR / "config"

# Download settings
DEFAULT_FORMAT = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"  # Best quality up to 1080p
MAX_CONCURRENT_DOWNLOADS = 3

# Daemon settings
DAEMON_PID_FILE = LOG_DIR / "daemon.pid"
DAEMON_LOG_FILE = LOG_DIR / "daemon.log"

# Create directories if they don't exist
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
