import os
import re

class ScriptScanner:
    def __init__(self):
        # Suspicious script patterns (PowerShell download cradles, obfuscation, execution shells)
        self.suspicious_patterns = {
            "powershell": re.compile(r"powershell\s+-(?:nop|noexit|w|window|enc|encodedcommand)", re.I),
            "download": re.compile(r"(?:downloadstring|downloadfile|curl\s|wget|xmlhttp|winhttp)", re.I),
            "obfuscation": re.compile(r"(?:eval\s*\(|exec\s*\(|base64|str_rot13|xor|hexdecode)", re.I),
            "persistence": re.compile(r"(?:regadd|wscript\.shell|schtasks|autorun)", re.I),
            "injection": re.compile(r"(?:virtualalloc|createremotethread|writeprocessmemory)", re.I)
        }

    def scan_file(self, filepath: str) -> dict:
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            
            matches = []
            for name, pattern in self.suspicious_patterns.items():
                if pattern.search(content):
                    matches.append(name.upper())
            
            if matches:
                return {
                    "status": "suspicious",
                    "matches": matches
                }
            return {
                "status": "clean",
                "matches": []
            }
        except Exception:
            return {
                "status": "clean",
                "matches": []
            }
