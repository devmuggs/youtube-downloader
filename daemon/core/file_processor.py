import os
import shutil

import ffmpeg


class FileProcessor:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def move(self, new_name: str):

        directory = os.path.dirname(self.file_path)
        is_absolute = os.path.isabs(new_name)
        new_path = new_name if is_absolute else os.path.join(directory, new_name)

        os.rename(self.file_path, new_path)

        print(f"File renamed to {new_path}")

    def copy(self, destination_path: str):
        shutil.copy2(self.file_path, destination_path)
        print(f"File copied to {destination_path}")

    def open(self):
        if os.name == "nt":  # Windows
            os.startfile(self.file_path)
        elif os.name == "posix":  # macOS or Linux
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            os.system(f'{opener} "{self.file_path}"')

    def trim(self, start_time, end_time):
        """
        Trims video/audio losslessly using ffmpeg-python.
        Times can be floats/integers representing seconds.
        """
        try:
            (
                ffmpeg.input(
                    self.file_path, ss=start_time, to=end_time
                )  # use 'ss' (seek) before input for faster processing
                .output(
                    f"{self.file_path}_trimmed.mp4", c="copy"
                )  # 'c:copy' prevents re-encoding
                .run(overwrite_output=True)
            )
            print(
                f"Successfully trimmed {self.file_path} to {self.file_path}_trimmed.mp4 losslessly."
            )
        except ffmpeg.Error as e:
            print("FFmpeg Error:", e.stderr.decode("utf8"))

    def convert_to_audio(self):
        """
        Converts video file to audio-only (mp3) using ffmpeg-python.
        """
        try:
            without_extension = os.path.splitext(self.file_path)[0]
            print(f"Converting {self.file_path} to audio-only...")
            (
                ffmpeg.input(self.file_path)
                .output(
                    f"{without_extension}.mp3", acodec="libmp3lame"
                )  # 'libmp3lame' is the default MP3 codec
                .run()
            )
            print(
                f"Successfully converted {self.file_path} to {without_extension}.mp3."
            )
        except ffmpeg.Error as e:
            print("FFmpeg Error:", e.stderr.decode("utf8"))
