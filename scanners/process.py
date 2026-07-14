import psutil
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ProcessScanner:
    def __init__(self):
        self.suspicious_paths = [
            'appdata\\local\\temp',
            'windows\\temp',
            'programdata'
        ]

    def scan_processes(self) -> list:
        """Scans running processes for suspicious indicators."""
        suspicious_procs = []
        
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cpu_percent']):
            try:
                info = proc.info
                exe_path = info.get('exe', '')
                
                if not exe_path:
                    continue
                    
                exe_path_lower = str(exe_path).lower()
                
                # Check for processes running from suspicious locations
                for susp_path in self.suspicious_paths:
                    if susp_path in exe_path_lower:
                        suspicious_procs.append({
                            "pid": info['pid'],
                            "name": info['name'],
                            "path": exe_path,
                            "reason": f"Running from suspicious directory: {susp_path}"
                        })
                        break
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
                
        return suspicious_procs
