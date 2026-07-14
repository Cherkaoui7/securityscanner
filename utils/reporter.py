import os
import json
from datetime import datetime

REPORT_DIR = os.path.join(os.path.dirname(__file__), '..', 'reports')
os.makedirs(REPORT_DIR, exist_ok=True)

class Reporter:
    def generate_report(self, scan_results: list, scan_type: str = "Custom Scan"):
        """
        Generates both JSON and HTML reports based on scan results.
        `scan_results` should be a list of dicts: {'file': 'path', 'status': 'clean/malicious', 'details': '...'}
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        threats_found = [r for r in scan_results if r.get('status') != 'clean']
        
        report_data = {
            "scan_type": scan_type,
            "timestamp": datetime.now().isoformat(),
            "total_scanned": len(scan_results),
            "threats_found": len(threats_found),
            "results": scan_results
        }
        
        # Save JSON
        json_path = os.path.join(REPORT_DIR, f"report_{timestamp}.json")
        with open(json_path, 'w') as f:
            json.dump(report_data, f, indent=4)
            
        # Save HTML
        html_path = os.path.join(REPORT_DIR, f"report_{timestamp}.html")
        self._generate_html(report_data, html_path)
        
        return json_path, html_path

    def _generate_html(self, data: dict, output_path: str):
        html_content = f"""
        <html>
        <head>
            <title>SecureShield Scan Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; background-color: #1e1e1e; color: #ffffff; padding: 20px; }}
                h1 {{ color: #00d2ff; }}
                .summary {{ margin-bottom: 20px; padding: 15px; background-color: #2b2b2b; border-radius: 8px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ padding: 10px; border: 1px solid #444; text-align: left; }}
                th {{ background-color: #333; }}
                .clean {{ color: #00ff00; }}
                .threat {{ color: #ff3333; font-weight: bold; }}
            </style>
        </head>
        <body>
            <h1>SecureShield Scan Report</h1>
            <div class="summary">
                <p><strong>Scan Type:</strong> {data['scan_type']}</p>
                <p><strong>Time:</strong> {data['timestamp']}</p>
                <p><strong>Total Files Scanned:</strong> {data['total_scanned']}</p>
                <p><strong>Threats Found:</strong> <span class="{'threat' if data['threats_found'] > 0 else 'clean'}">{data['threats_found']}</span></p>
            </div>
            <h2>Detailed Results</h2>
            <table>
                <tr>
                    <th>File</th>
                    <th>Status</th>
                    <th>Details</th>
                </tr>
        """
        
        for res in data['results']:
            status_class = "threat" if res['status'] != 'clean' else "clean"
            details = res.get('details', 'No threats detected')
            html_content += f"""
                <tr>
                    <td>{res['file']}</td>
                    <td class="{status_class}">{res['status'].upper()}</td>
                    <td>{details}</td>
                </tr>
            """
            
        html_content += """
            </table>
        </body>
        </html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
