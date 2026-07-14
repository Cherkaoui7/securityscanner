import os
import sys
import customtkinter as ctk

# Ensure we can import from the current directory modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from scanners import SignatureScanner, YaraScanner, EntropyScanner, PEAnalyzer, RealtimeMonitor, ProcessScanner, StartupScanner, ScriptScanner, PDFScanner, ArchiveScanner, VirusTotalScanner, NetworkScanner, USBScanner
from utils.file_utils import get_all_files, is_safe_to_scan
from config import MAX_FILE_SIZE_MB, SUPPORTED_SCRIPTS
from gui.main_window import MainWindow
from ai.predictor import Predictor
from quarantine.manager import QuarantineManager
from utils.reporter import Reporter
from utils.scheduler import BackgroundScheduler

# Set CustomTkinter theme and color
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ScanController:
    def __init__(self):
        self.is_scanning = False
        self.is_cancelled = False
        self.db_manager = DatabaseManager()
        self.sig_scanner = SignatureScanner(self.db_manager)
        self.yara_scanner = YaraScanner()
        self.entropy_scanner = EntropyScanner()
        self.pe_analyzer = PEAnalyzer()
        self.process_scanner = ProcessScanner()
        self.startup_scanner = StartupScanner()
        self.script_scanner = ScriptScanner()
        self.pdf_scanner = PDFScanner()
        self.archive_scanner = ArchiveScanner()
        self.vt_scanner = VirusTotalScanner()
        self.network_scanner = NetworkScanner()
        self.usb_scanner = USBScanner()
        
        # Initialize AI, Quarantine, Reporting
        self.predictor = Predictor()
        self.quarantine_mgr = QuarantineManager(self.db_manager)
        self.reporter = Reporter()
        # Initialize background scheduler but DO NOT start it automatically
        self.scheduler = BackgroundScheduler(self)
        # self.scheduler.start() # Disabled per user request
        
        # Realtime callback wrapper
        self.rt_logger_callback = None
        self.realtime_monitor = RealtimeMonitor(self._realtime_callback)
        
        self.active_modules = {
            "Signature\nScanner": True,
            "YARA\nEngine": True,
            "Heuristic\nAnalysis": True,
            "Script\nAnalyzer": True,
            "Network\nMonitor": False,
            "USB\nProtection": False,
            "Startup\nScanner": True
        }

    def cancel_scan(self):
        self.is_cancelled = True

    def toggle_module(self, name, is_enabled):
        self.active_modules[name] = is_enabled

    def _realtime_callback(self, filepath):
        if self.rt_logger_callback:
            self.rt_logger_callback(f"\n[REALTIME] Intercepted new/modified file: {filepath}")
            # Run a single file scan
            self.scan_file(filepath, self.rt_logger_callback)

    def toggle_realtime(self, enabled: bool, logger_callback):
        self.rt_logger_callback = logger_callback
        if enabled:
            target_path = os.path.expanduser('~')
            self.realtime_monitor.start(target_path)
            logger_callback(f"Real-time protection enabled")
        else:
            self.realtime_monitor.stop()
            logger_callback("Real-time protection disabled")

    def run_system_scan(self, logger_callback):
        self.is_scanning = True
        self.is_cancelled = False
        try:
            logger_callback("Starting System Scan...")
            if self.is_cancelled:
                logger_callback("\n⚠️ Scan cancelled by user.", tag="suspicious")
                return
            
            # 1. Process Scan
            logger_callback("\n[+] Scanning Running Processes...")
            suspicious_procs = self.process_scanner.scan_processes()
            if suspicious_procs:
                for proc in suspicious_procs:
                    if self.is_cancelled:
                        break
                    logger_callback(f"[!] SUSPICIOUS PROCESS: {proc['name']} (PID: {proc['pid']}) - {proc['reason']}")
            else:
                logger_callback("No suspicious processes found.")

            if self.is_cancelled:
                logger_callback("\n⚠️ Scan cancelled by user.", tag="suspicious")
                return

            # 2. Startup Scan
            logger_callback("\n[+] Scanning Startup Registry Keys...")
            startup_items = self.startup_scanner.scan_startup_entries()
            logger_callback(f"Found {len(startup_items)} startup items.")
            for item in startup_items:
                if self.is_cancelled:
                    break
                # We could hash the path here if it points to a file, but for Phase 2 we just list them
                logger_callback(f"  -> {item['name']}: {item['path']}")
                
            if self.is_cancelled:
                logger_callback("\n⚠️ Scan cancelled by user.", tag="suspicious")
                return
                
            logger_callback("\nSystem Scan Complete.")
        finally:
            self.is_scanning = False

    def scan_file(self, filepath: str, logger_callback) -> dict:
        self.db_manager.increment_scanned_count()
        if not is_safe_to_scan(filepath, max_size_mb=MAX_FILE_SIZE_MB):
            logger_callback(f"[SKIPPED] {filepath} (Too large or unsafe)")
            return {"file": filepath, "status": "skipped", "details": "Too large"}
        
        is_malicious = False
        is_suspicious = False
        malware_name = ""

        # 1. Archive Scan
        if self.archive_scanner.is_archive(filepath):
            logger_callback(f"[*] Extracting archive: {os.path.basename(filepath)}")
            temp_dir = self.archive_scanner.extract_archive(filepath)
            if temp_dir:
                archive_malicious = False
                archive_malware = []
                for root, _, files in os.walk(temp_dir):
                    for file in files:
                        ext_file = os.path.join(root, file)
                        # Recursive call
                        res = self._scan_single_file(ext_file, logger_callback)
                        if res and res.get('status') == 'malicious':
                            archive_malicious = True
                            archive_malware.append(res.get('details', 'Unknown'))
                            
                self.archive_scanner.cleanup(temp_dir)
                
                if archive_malicious:
                    is_malicious = True
                    malware_name = f"Archive.Payload ({', '.join(set(archive_malware))})"
                    logger_callback(f"🛑 [DANGEROUS] MALICIOUS ARCHIVE DETECTED: {malware_name}", tag="malicious")
                else:
                    logger_callback(f"✅ [CLEAN] Archive {os.path.basename(filepath)} is clean.", tag="clean")
                    return {"file": filepath, "status": "clean", "details": ""}
            else:
                logger_callback(f"[-] Failed to extract archive: {os.path.basename(filepath)}")
                return {"file": filepath, "status": "error", "details": "Extraction failed"}
        
        # 2. Signature Scan
        if not is_malicious:
            sig_result = self.sig_scanner.scan_file(filepath)
            if sig_result.get("status") == "malicious":
                malware_name = sig_result.get('malware_name')
                logger_callback(f"🛑 [DANGEROUS] MALWARE DETECTED (Signature): {malware_name}", tag="malicious")
                is_malicious = True

        # 3. YARA Scan
        if not is_malicious:
            yara_result = self.yara_scanner.scan_file(filepath)
            if yara_result.get("status") == "malicious":
                matches = yara_result.get('matches', [])
                malware_name = f"YARA.{matches[0] if matches else 'Match'}"
                logger_callback(f"🛑 [DANGEROUS] YARA MATCH: {', '.join(matches)}", tag="malicious")
                is_malicious = True
                
        # 4. VirusTotal Scan
        if not is_malicious and self.vt_scanner.api_key:
            vt_res = self.vt_scanner.scan_file(filepath)
            if vt_res.get("status") == "suspicious":
                malware_name = f"VirusTotal.Community ({vt_res.get('malicious_votes')} flags)"
                logger_callback(f"🛑 [DANGEROUS] VIRUSTOTAL ALERT: {malware_name}", tag="malicious")
                is_malicious = True
            
        # 3. File-Type Specific Scans
        if not is_malicious:
            ext = os.path.splitext(filepath)[1].lower()
            
            if ext in SUPPORTED_SCRIPTS:
                script_res = self.script_scanner.scan_file(filepath)
                if script_res.get("status") == "suspicious":
                    malware_name = "Suspicious.Script"
                    logger_callback(f"❗ [SUSPICIOUS] SCRIPT: {', '.join(script_res.get('matches', []))}", tag="suspicious")
                    is_malicious = True
                    
            elif ext == '.pdf':
                pdf_res = self.pdf_scanner.scan_file(filepath)
                if pdf_res.get("status") == "suspicious":
                    malware_name = "Suspicious.PDF"
                    logger_callback(f"❗ [SUSPICIOUS] PDF: {', '.join(pdf_res.get('matches', []))}", tag="suspicious")
                    is_malicious = True

            elif ext in ['.exe', '.dll']:
                # Static PE anomalies
                pe_result = self.pe_analyzer.scan_file(filepath)
                if pe_result.get("status") == "suspicious":
                    logger_callback(f"❗ [SUSPICIOUS] PE: {pe_result.get('reason')}", tag="suspicious")
                    is_suspicious = True
                    # Don't immediately quarantine just for PE anomalies, let AI decide
                    
                # AI Heuristics Prediction
                ai_result = self.predictor.predict(filepath)
                if ai_result.get("status") == "suspicious":
                    prob = ai_result.get('probability', 0) * 100
                    malware_name = f"AI.Heuristic.{prob:.1f}%"
                    logger_callback(f"🛑 [DANGEROUS] AI HEURISTIC ALERT: {prob:.1f}% probability of malware", tag="malicious")
                    is_malicious = True

        # 4. Entropy Scan (For generic obfuscation warning)
        if not is_malicious:
            entropy_result = self.entropy_scanner.scan_file(filepath)
            if entropy_result.get("status") == "suspicious":
                entropy_val = entropy_result.get('entropy', 0)
                logger_callback(f"❗ [SUSPICIOUS]: High Entropy ({entropy_val:.2f})", tag="suspicious")
                is_suspicious = True

        # Action Phase
        if is_malicious:
            logger_callback(f"[*] Attempting to quarantine {os.path.basename(filepath)}...")
            success = self.quarantine_mgr.quarantine_file(filepath, malware_name)
            if success:
                logger_callback(f"🛑 [DANGEROUS] QUARANTINED: {os.path.basename(filepath)}", tag="malicious")
            else:
                logger_callback(f"[-] FAILED to quarantine: {os.path.basename(filepath)}")
            return {"file": filepath, "status": "malicious", "details": malware_name}
        elif is_suspicious:
            return {"file": filepath, "status": "suspicious", "details": ""}
        else:
            logger_callback(f"✅ [CLEAN] {filepath}", tag="clean")
            return {"file": filepath, "status": "clean", "details": ""}

    def run_custom_scan(self, directory: str, logger_callback, progress_callback=None):
        if not os.path.exists(directory):
            logger_callback(f"Error: Directory {directory} does not exist.", tag="malicious")
            return

        self.is_scanning = True
        self.is_cancelled = False
        scan_results = []
        try:
            all_files = list(get_all_files(directory))
            total_files = len(all_files)
            
            for i, filepath in enumerate(all_files):
                if self.is_cancelled:
                    logger_callback("\n⚠️ Scan cancelled by user.", tag="suspicious")
                    break
                    
                if progress_callback and total_files > 0:
                    progress_callback(i / total_files)
                    
                if not is_safe_to_scan(filepath, MAX_FILE_SIZE_MB):
                    logger_callback(f"Skipping {filepath} (Too large or inaccessible)")
                    continue

                logger_callback(f"Scanning: {filepath}")
                res = self.scan_file(filepath, logger_callback)
                if res:
                    scan_results.append(res)
                    
            if progress_callback:
                progress_callback(1.0)
                    
            # Generate report
            if scan_results:
                json_path, html_path = self.reporter.generate_report(scan_results, scan_type=f"Custom Scan: {directory}")
                logger_callback(f"\n[+] Scan Complete. Reports saved to:")
                logger_callback(f"    {html_path}")
        finally:
            self.is_scanning = False

if __name__ == "__main__":
    controller = ScanController()
    app = MainWindow(controller)
    app.mainloop()
