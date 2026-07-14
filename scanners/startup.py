import winreg
from utils.logger import setup_logger

logger = setup_logger(__name__)

class StartupScanner:
    def __init__(self):
        self.registry_keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce")
        ]

    def scan_startup_entries(self) -> list:
        """Scans common registry run keys for startup entries."""
        startup_items = []
        
        for hkey, subkey in self.registry_keys:
            try:
                key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_READ)
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        startup_items.append({
                            "name": name,
                            "path": value,
                            "location": subkey
                        })
                        i += 1
                    except OSError:
                        break # No more items
                winreg.CloseKey(key)
            except PermissionError:
                logger.warning(f"Permission denied accessing {subkey}")
            except FileNotFoundError:
                pass # Key doesn't exist
            except Exception as e:
                logger.error(f"Error reading registry key {subkey}: {e}")

        return startup_items
