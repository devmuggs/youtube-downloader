from dataclasses import dataclass
from typing import Callable, Optional
import yt_dlp

from ..logger import logger
from ..map import Map
from ..queue import Queue
from ..dependency import Dependency


class DownloadJob:
    """Class representing a download job."""

    def __init__(self, url, options=None):
        self.url = url
        self.options = options or {}
        self.status = "queued"
        self.error = None


class YoutubeDownloaderOptions:
    output_template: str = "%(title)s.%(ext)s"
    format: str = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    merge_format: str = "mp4"
    postprocessors: list[dict] = [
        {
            "key": "FFmpegVideoConvertor",
            "preferedformat": "mp4",
        }
    ]


DownloadQueueCallback = Callable[[DownloadJob, Callable[[DownloadJob], None]], None]


class YoutubeDownloader:
    """Class wrapping youtube-dl functionality."""

    download_queue: Queue[DownloadJob] = Queue()
    active_downloads: Map[str, DownloadJob] = Map()
    options: YoutubeDownloaderOptions
    is_downloading: bool = False
    output_directory: str = "downloads"

    def __init__(
        self,
        output_directory: Optional[str] = None,
    ):
        logger.debug("Initializing YoutubeDownloader instance")
        self._check_dependencies()

        self.options = YoutubeDownloaderOptions()
        if output_directory:
            self.output_directory = output_directory
        self.download_queue = Queue(
            on_enqueue=lambda _: (
                self._process_downloads() if not self.is_downloading else None
            ),
            on_dequeue=lambda job: logger.debug(f"Dequeued job for URL: {job.url}"),
        )

    def _check_dependencies(self):
        """Check for required dependencies."""
        for dep in [
            ("ffmpeg", "https://ffmpeg.org/download.html"),
            ("yt-dlp", "https://github.com/yt-dlp/yt-dlp#installation"),
        ]:
            Dependency.verify(*dep)

    def _on_progress_hook(self, d):
        """Progress hook for yt-dlp."""
        if d["status"] == "downloading":
            logger.debug(
                f"Downloading: {d['_percent_str']} of {d['_total_bytes_str']} at {d['_speed_str']}"
            )
        elif d["status"] == "finished":
            logger.info("Download finished, now post-processing...")

    def enqueue_download(self, url: str, options: dict | None = None) -> DownloadJob:
        """Enqueue a new download job."""
        job = DownloadJob(url, options)
        self.download_queue.enqueue(job)

        if not self.is_downloading:
            self._process_downloads()

        logger.info(f"Enqueued download job for URL: {url}")

    def _process_downloads(self, callback: DownloadQueueCallback | None = None):
        """Process the download queue."""
        self.is_downloading = True

        while not self.download_queue.is_empty():
            job = self.download_queue.dequeue()
            if job:
                logger.info(f"Starting download for URL: {job.url}")
                job.status = "downloading"
                self.active_downloads.set(job.url, job)

                ytdlp_options = {
                    "outtmpl": f"{self.output_directory}/{self.options.output_template}",
                    "format": self.options.format,
                    "merge_output_format": self.options.merge_format,
                    "postprocessors": self.options.postprocessors,
                    "progress_hooks": [self._on_progress_hook],
                }

                if job.options:
                    ytdlp_options.update(job.options)

                try:
                    with yt_dlp.YoutubeDL(ytdlp_options) as ytdlp:
                        ytdlp.download([job.url])
                    job.status = "completed"
                    logger.info(f"Completed download for URL: {job.url}")

                except Exception as e:
                    job.status = "failed"
                    job.error = str(e)
                    logger.error(f"Failed download for URL: {job.url} with error: {e}")

                self.active_downloads.delete(job.url)

                if callback:
                    callback(job, lambda j: None)

        self.is_downloading = False

    def get_active_downloads(self) -> list[DownloadJob]:
        """Get a list of active download jobs."""
        return self.active_downloads.values()

    def set_output_directory(self, directory: str) -> None:
        """Set the output directory for downloads."""
        self.output_directory = directory
        logger.info(f"Output directory set to: {directory}")


__all__ = [
    "YoutubeDownloader",
    "youtube_downloader",
    "DownloadJob",
    "YoutubeDownloaderOptions",
]
