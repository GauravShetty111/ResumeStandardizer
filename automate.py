from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import os
from agent import get_response

INPUT_DIR = "ResumeFolder"
OUTPUT_DIR = "OutputFolder"

class ResumeFolderHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            self.process(event.src_path,event_type="CREATED")
    def on_modified(self,event):
        if not event.is_directory:
            self.process(event.src_path, event_type="MODIFIED")
    def process(self,file_path,event_type):
        if not file_path.lower().endswith((".pdf",".docx")):
            return
        print(f"File Detected{file_path}")
        get_response(file_path)


# if __name__ == "__main__":
#     event_handler = ResumeFolderHandler()
#     observer = Observer()
#     observer.schedule(event_handler, INPUT_DIR, recursive=False)
#     print(f"[INFO] Watching folder: {INPUT_DIR}")
#     observer.start()

#     try:
#         while True:
#             time.sleep(1)
#     except KeyboardInterrupt:
#         observer.stop()

#     observer.join()



