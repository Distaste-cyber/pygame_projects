
import time
import shutil
import os

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer
from os.path import splitext, join, exists
from os import scandir, rename

 

source_dir = "/home/muhammad/Downloads"
dest_dir_music = "/home/muhammad/Downloads/Music"
dest_dir_video = "/home/muhammad/Downloads/Videos"
dest_dir_image = "/home/muhammad/Downloads/Images"
dest_dir_sfx = "/home/muhammad/Downloads/SFX"
dest_dir_iso = "/home/muhammad/Downloads/Bundled"
dest_dir_archives = "/home/muhammad/Downloads/Archives"
dest_dir_docuements = "/home/muhammad/Downloads/Documents"

import logging

# ? supported image types
image_extensions = [".jpg", ".jpeg", ".jpe", ".jif", ".jfif", ".jfi", ".png", ".gif", ".webp", ".tiff", ".tif", ".psd", ".raw", ".arw", ".cr2", ".nrw",
                    ".k25", ".bmp", ".dib", ".heif", ".heic", ".ind", ".indd", ".indt", ".jp2", ".j2k", ".jpf", ".jpf", ".jpx", ".jpm", ".mj2", ".svg", ".svgz", ".ai", ".eps", ".ico"]
# ? supported Video types
video_extensions = [".webm", ".mpg", ".mp2", ".mpeg", ".mpe", ".mpv", ".ogg",
                    ".mp4", ".mp4v", ".m4v", ".avi", ".wmv", ".mov", ".qt", ".flv", ".swf", ".avchd"]
# ? supported Audio types
audio_extensions = [".m4a", ".flac", "mp3", ".wav", ".wma", ".aac"]
# ? supported Document types
document_extensions = [".doc", ".docx", ".odt",
                       ".pdf", ".xls", ".xlsx", ".ppt", ".pptx"]

compressed_archives = [
    ".zip", ".rar", ".7z",  ".tar", ".gz",  ".tgz", ".bz2",  
    ".tbz",  ".tbz2",  ".xz", ".txz",  ".lz",  ".lzma",  ".tlz", ".zst",
     ".tzst", ".arj",  ".ace",  ".z",   ".zoo",    
]

bundled_formats = [
    ".iso", ".dmg", ".cab", ".apk", ".jar", ".war", ".ear", ".cbr",
     ".cbz", ".appimage", ".msi", ".deb", ".rpm", ".pkg", 
]

def makeUnique(dest, name):
    filename, extension = splitext(name)
    counter = 1
    while exists(f"{dest}/{name}"):
        name = f"{filename}({str(counter)}){extension}"
        counter += 1

    return name


def move_file(dest, entry, name):
    # ensure destination directory exists
    if not exists(dest):
        os.makedirs(dest)

    # build destination path
    target = join(dest, name)

    # if file already exists, make unique name
    if exists(target):
        name = makeUnique(dest, name)
        target = join(dest, name)

    shutil.move(entry.path, target)

class MoverHandler(FileSystemEventHandler):
    def on_created(self, event):  # changed from on_modified
        if event.is_directory:
            return
        with scandir(source_dir) as entries:
            for entry in entries:
                if entry.is_file():
                    name = entry.name
                    # skip incomplete downloads
                    if name.endswith(".part") or name.endswith(".crdownload"):
                        continue
                    self.check_audio_files(entry, name)
                    self.check_video_files(entry, name)
                    self.check_image_files(entry, name)
                    self.check_document_files(entry, name)
                    self.check_archived_files(entry, name)
                    self.check_bundled_files(entry, name)

    def check_audio_files(self, entry, name):  # * Checks all Audio Files
        for audio_extension in audio_extensions:
            if name.endswith(audio_extension) or name.endswith(audio_extension.upper()):

                dest = dest_dir_music
                move_file(dest, entry, name)
                logging.info(f"Moved audio file: {name}")

    def check_video_files(self, entry, name):  # * Checks all Video Files
        for video_extension in video_extensions:
            if name.endswith(video_extension) or name.endswith(video_extension.upper()):
                move_file(dest_dir_video, entry, name)
                logging.info(f"Moved video file: {name}")

    def check_image_files(self, entry, name):  # * Checks all Video Files
        for image_extension in image_extensions:
            if name.endswith(image_extension) or name.endswith(image_extension.upper()):
                move_file(dest_dir_image, entry, name)
                logging.info(f"Moved video file: {name}")
    
    def check_document_files(self, entry, name):  # * Checks all Video Files
        for document_extension in document_extensions:
            if name.endswith(document_extension) or name.endswith(document_extension.upper()):
                move_file(dest_dir_docuements, entry, name)
                logging.info(f"Moved video file: {name}")

    def check_archived_files(self, entry, name):  # * Checks all Video Files
        for archived_extension in compressed_archives:
            if name.endswith(archived_extension) or name.endswith(archived_extension.upper()):
                move_file(dest_dir_archives, entry, name)
                logging.info(f"Moved video file: {name}")

    def check_bundled_files(self, entry, name):  # * Checks all Video Files
        for appimage_extension in bundled_formats:
            if name.endswith(appimage_extension) or name.endswith(appimage_extension.upper()):
                move_file(dest_dir_iso, entry, name)
                logging.info(f"Moved video file: {name}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S')

    event_handler = MoverHandler()
    observer = Observer()
    path = source_dir
    observer.schedule(event_handler, path, recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        observer.stop()
    finally:
        observer.stop()
        observer.join()