import time
import threading
from datetime import datetime, timedelta
from utils.logger import setup_logger

logger = setup_logger(__name__)

class BackgroundScheduler:
    def __init__(self, controller):
        self.controller = controller
        self.running = False
        self.thread = None
        self.daily_scan_time = None # e.g. "02:00"

    def start(self, daily_scan_time: str = "02:00"):
        """Starts the background scheduler thread."""
        if self.running:
            return
            
        self.daily_scan_time = daily_scan_time
        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info(f"Background scheduler started. Daily scan scheduled for {self.daily_scan_time}")

    def stop(self):
        """Stops the background scheduler."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("Background scheduler stopped.")

    def _run_loop(self):
        while self.running:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            
            if current_time == self.daily_scan_time:
                logger.info("Triggering Scheduled Daily System Scan...")
                # Run the system scan in the background
                def _dummy_logger(msg):
                    pass # Or log to file
                    
                self.controller.run_system_scan(_dummy_logger)
                
                # Sleep for 61 seconds to avoid triggering multiple times in the same minute
                time.sleep(61)
            else:
                # Check every 30 seconds
                time.sleep(30)
