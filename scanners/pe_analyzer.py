import pefile
from utils.logger import setup_logger

logger = setup_logger(__name__)

class PEAnalyzer:
    def __init__(self):
        # Suspicious APIs often used by malware (simplified list)
        self.suspicious_imports = {
            'VirtualAlloc', 'VirtualProtect', 'CreateRemoteThread',
            'WriteProcessMemory', 'LoadLibraryA', 'GetProcAddress',
            'URLDownloadToFileA', 'WSAStartup', 'ShellExecuteA', 'WinExec'
        }

    def scan_file(self, filepath: str) -> dict:
        try:
            # Check if file is PE (starts with MZ)
            with open(filepath, 'rb') as f:
                if f.read(2) != b'MZ':
                    return {"status": "clean", "message": "Not a PE file"}

            pe = pefile.PE(filepath)
            
            # 1. Analyze Imports
            found_suspicious_imports = []
            if hasattr(pe, 'DIRECTORY_ENTRY_IMPORT'):
                for entry in pe.DIRECTORY_ENTRY_IMPORT:
                    for imp in entry.imports:
                        if imp.name:
                            name = imp.name.decode('utf-8', 'ignore')
                            if name in self.suspicious_imports:
                                found_suspicious_imports.append(name)

            # 2. Analyze Sections for high entropy (packed)
            suspicious_sections = []
            for section in pe.sections:
                entropy = section.get_entropy()
                name = section.Name.decode('utf-8', 'ignore').rstrip('\x00')
                if entropy > 7.4: # Packed sections have high entropy
                    suspicious_sections.append(f"{name} (Entropy: {entropy:.2f})")

            pe.close()

            if found_suspicious_imports or suspicious_sections:
                return {
                    "status": "suspicious",
                    "reason": "pe_anomalies",
                    "suspicious_imports": found_suspicious_imports,
                    "suspicious_sections": suspicious_sections
                }

            return {"status": "clean"}

        except pefile.PEFormatError:
            return {"status": "clean", "message": "Invalid PE format"}
        except Exception as e:
            logger.error(f"PE Analysis failed for {filepath}: {e}")
            return {"status": "error", "message": str(e)}
