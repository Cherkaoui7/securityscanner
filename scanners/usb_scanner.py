import os
import string

class USBScanner:
    def __init__(self):
        # On Windows, we check which drive letters exist
        self.available_drives = [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]
        
    def check_for_new_drives(self):
        """Check if any new drives have been mounted since last check."""
        current_drives = [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]
        new_drives = [d for d in current_drives if d not in self.available_drives]
        
        # Update our known drives
        self.available_drives = current_drives
        
        return new_drives
