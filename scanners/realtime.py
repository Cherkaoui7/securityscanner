import time
import os
import concurrent.futures
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from utils.logger import setup_logger

logger = setup_logger(__name__)

class RealtimeEventHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        self.recent_events = set()
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=5)

    def on_created(self, event):
        if not event.is_directory:
            self._handle_event(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._handle_event(event.src_path)

    def _handle_event(self, filepath):
        # Only monitor potentially risky files in real-time (executables, scripts, etc.)
        # This prevents the engine from aggressively scanning every single text file or cache update
        ext = os.path.splitext(filepath)[1].lower()
        high_risk_exts = ['.exe', '.dll', '.bat', '.cmd', '.ps1', '.vbs', '.js', '.msi', '.scr', '.pif', '.zip', '.rar']
        
        if ext not in high_risk_exts or "AppData" in filepath:
            return

        # Prevent rapid duplicate triggers for the same file
        if filepath in self.recent_events:
            return
        
        self.recent_events.add(filepath)
        # Clear recent events after a short delay (simple throttling)
        if len(self.recent_events) > 1000:
            self.recent_events.clear()

        # Submit task to thread pool so watchdog thread is not blocked
        self.executor.submit(self._delayed_scan, filepath)
        
    def _delayed_scan(self, filepath):
        # Let the file settle on disk before scanning
        time.sleep(0.5) 
        if os.path.exists(filepath):
            logger.info(f"Realtime Monitor caught file: {filepath}")
            self.callback(filepath)


class RealtimeMonitor:
    def __init__(self, scan_callback):
        self.observer = Observer()
        self.handler = RealtimeEventHandler(scan_callback)
        self.is_running = False

    def start(self, path: str):
        if self.is_running:
            return
        
        if not os.path.exists(path):
            logger.error(f"Cannot monitor non-existent path: {path}")
            return

        self.observer.schedule(self.handler, path, recursive=True)
        self.observer.start()
        self.is_running = True
        logger.info(f"Real-Time Protection STARTED on {path}")

    def stop(self):
        if not self.is_running:
            return
            
        self.observer.stop()
        self.observer.join()
        self.is_running = False
        logger.info("Real-Time Protection STOPPED")
