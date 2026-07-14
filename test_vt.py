import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scanners.virustotal import VirusTotalScanner

def test_virustotal():
    vt = VirusTotalScanner()
    print(f"Loaded API Key: {vt.api_key[:10]}...")

    # Create an EICAR test file to simulate a known malicious signature
    eicar_path = "eicar_test.txt"
    with open(eicar_path, "w") as f:
        f.write("X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*")
    
    print("\n[+] Scanning EICAR Test File...")
    result_malicious = vt.scan_file(eicar_path)
    print(f"Result: {result_malicious}")
    
    print("\n[+] Scanning Benign File (main.py)...")
    result_benign = vt.scan_file("main.py")
    print(f"Result: {result_benign}")

    # Cleanup
    if os.path.exists(eicar_path):
        os.remove(eicar_path)

if __name__ == "__main__":
    test_virustotal()
