#!/usr/bin/env python3
"""
YouTube Downloader Daemon

A system daemon that handles YouTube video downloads in the background.
"""

from enum import Enum
import os
import sys
from typing import Any, Callable

from core.logger import logger
from core.downloader.downloader import YoutubeDownloader
from core.settings import settings
from core.file_processor import FileProcessor

import tkinter as tk
from tkinter import filedialog


class ApplicationOptionMode(Enum):
    """Enumeration for application option modes."""

    Daemon = "daemon"
    Cli = "cli"
    Server = "server"


class ApplicationOptions:
    """Class representing application options."""

    mode: ApplicationOptionMode = ApplicationOptionMode.Cli
    output_directory: str = "downloads"
    log_level: str = "INFO"
    settings_location: str = "settings.yml"


def args_to_options(args: list[str]) -> ApplicationOptions:
    """Convert command-line arguments to application options."""

    logger.debug(f"Parsing command-line arguments: {args}")

    options = ApplicationOptions()

    if "--daemon" in args:
        options.mode = ApplicationOptionMode.Daemon.value
    elif "--server" in args:
        options.mode = ApplicationOptionMode.Server.value
    else:
        options.mode = ApplicationOptionMode.Cli.value

    if "--output-dir" in args:
        idx = args.index("--output-dir") + 1
        if idx < len(args):
            options.output_directory = args[idx]
            settings.set("downloads.output_dir", options.output_directory)

    if "--log-level" in args:
        idx = args.index("--log-level") + 1
        if idx < len(args):
            options.log_level = args[idx]
            settings.set("logs.level", options.log_level)

    return options


class CLI_Option[T]:
    """Class representing a CLI option."""

    name: str
    description: str
    on_select: Callable
    options: list["CLI_Option[Any]"] | None = None

    def __init__(
        self,
        name: str,
        description: str,
        on_select: Callable,
        options: list["CLI_Option[Any]"] | None = None,
    ):
        self.name = name
        self.description = description
        self.on_select = on_select
        self.options = options


def select_output_directory():
    """Open a dialog to select output directory."""
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    root.attributes("-topmost", True)  # Bring to front
    directory = filedialog.askdirectory(title="Select Output Directory")
    root.attributes("-topmost", False)  # Reset
    root.destroy()
    print(f"Selected output directory: {directory}")
    return directory if directory else "downloads"


log_level_string_int_mapping = {
    "DEBUG": 0,
    "INFO": 1,
    "WARNING": 2,
    "ERROR": 3,
}

log_level_int_string_mapping = {
    0: "DEBUG",
    1: "INFO",
    2: "WARNING",
    3: "ERROR",
}


class CLI_Menu:
    """Class representing a CLI menu."""

    options: list[CLI_Option[Any]]

    def __init__(
        self,
        title: str,
        options: list[CLI_Option[Any]] = [],
        render_options: Callable[[], list[CLI_Option[Any]]] | None = None,
        do_once: bool = False,
    ):
        self.title = title
        self.options = options
        self.render_options = render_options
        self.do_once = do_once

    def run(self):
        while True:
            self.options = (
                self.render_options() if self.render_options else self.options
            )
            print(f"\n{self.title} Menu:")

            for idx, option in enumerate(self.options):
                print(f"[{idx + 1}] - {option.description}")

            choice = input("Select an option (or hit enter to quit): ")
            if choice == "":
                break

            try:
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(self.options):
                    option = self.options[choice_idx]
                    option.on_select()
                else:
                    print("Invalid choice.")

                if self.do_once:
                    break
            except ValueError:
                print("Invalid input.")


youtube_downloader = YoutubeDownloader(
    output_directory=settings.get("downloads.output_dir", "downloads")
)

cli = CLI_Menu(
    title="YouTube Downloader",
    render_options=lambda: [
        CLI_Option(
            name="set_output_directory",
            description=f"Set Output Directory ({youtube_downloader.output_directory})",
            on_select=lambda: (
                directory := select_output_directory(),
                youtube_downloader.set_output_directory(directory),
                settings.set("downloads.output_dir", directory),
            ),
        ),
        CLI_Option(
            name="enqueue_download",
            description="Enqueue a Download",
            on_select=lambda: youtube_downloader.enqueue_download(
                input("Enter YouTube URL to download: ")
            ),
        ),
        CLI_Option(
            name="change_log_level",
            description=f"Change Log Level ({log_level_int_string_mapping[logger.level]})",
            on_select=lambda: CLI_Menu(
                title="Log Level (Not Implemented)",
                do_once=True,
                options=[
                    CLI_Option(
                        name="set_debug",
                        description="Set Log Level to DEBUG",
                        on_select=lambda: print("DEBUG"),
                    ),
                    CLI_Option(
                        name="set_info",
                        description="Set Log Level to INFO",
                        on_select=lambda: print("INFO"),
                    ),
                    CLI_Option(
                        name="set_warning",
                        description="Set Log Level to WARNING",
                        on_select=lambda: print("WARNING"),
                    ),
                    CLI_Option(
                        name="set_error",
                        description="Set Log Level to ERROR",
                        on_select=lambda: print("ERROR"),
                    ),
                ],
            ).run(),
        ),
        CLI_Option(
            name="file_browser",
            description=f"Inspect Downloaded Files",
            on_select=lambda: CLI_Menu(
                title="Downloaded Files",
                options=[
                    CLI_Option(
                        name="list_files",
                        description=f"List all downloaded files in {youtube_downloader.output_directory}",
                        on_select=lambda: CLI_Menu(
                            title="Downloaded Files List",
                            render_options=lambda: [
                                CLI_Option(
                                    name=file,
                                    description=file,
                                    on_select=lambda f=file: CLI_Menu(
                                        title=f"File: {f}",
                                        options=[
                                            CLI_Option(
                                                name="rename_file",
                                                description="Rename this file",
                                                on_select=lambda: FileProcessor()
                                                .rename_file(
                                                    os.path.join(
                                                        youtube_downloader.output_directory,
                                                        f,
                                                    )
                                                )
                                                .rename_file(
                                                    input("Enter new file name: ")
                                                ),
                                            ),
                                            CLI_Option(
                                                name="open_file",
                                                description="Open this file",
                                                on_select=lambda: FileProcessor(
                                                    os.path.join(
                                                        youtube_downloader.output_directory,
                                                        f,
                                                    )
                                                ).open(),
                                            ),
                                            CLI_Option(
                                                name="convert_to_audio",
                                                description="Convert this file to audio",
                                                on_select=lambda: FileProcessor(
                                                    os.path.join(
                                                        youtube_downloader.output_directory,
                                                        f,
                                                    )
                                                ).convert_to_audio(),
                                            ),
                                        ],
                                    ).run(),
                                )
                                for file in os.listdir(
                                    youtube_downloader.output_directory
                                )
                            ],
                        ).run(),
                    ),
                    CLI_Option(
                        name="delete_file",
                        description="Delete a downloaded file",
                        on_select=lambda: youtube_downloader.delete_file(
                            input("Enter the name of the file to delete: ")
                        ),
                    ),
                ],
            ).run(),
        ),
    ],
)


def main():
    """Main entry point."""
    try:
        application_options = args_to_options(sys.argv[1:])
        logger.info(f"Starting YouTube Downloader in {application_options.mode} mode")

        youtube_downloader_instance = YoutubeDownloader()
        if application_options.output_directory:
            youtube_downloader_instance.set_output_directory(
                application_options.output_directory
            )

        if application_options.mode == ApplicationOptionMode.Daemon.value:
            logger.info("Running in daemon mode")
            # Daemon mode logic here (out of scope for this example)
        elif application_options.mode == ApplicationOptionMode.Server.value:
            logger.info("Running in server mode")
            # Server mode logic here (will create a flask or fastapi server)
        elif application_options.mode == ApplicationOptionMode.Cli.value:
            logger.info("Running in CLI mode")
            # CLI mode logic here
            cli.run()
        else:
            logger.error("Unknown application mode")
            sys.exit(1)

    except Exception as e:
        logger.error(f"Daemon encountered an error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    logger.info("Starting YouTube Downloader Daemon")
    main()
