import subprocess

class NetworkScanner:
    def __init__(self):
        pass
        
    def scan_active_connections(self):
        """Basic lightweight network scanner using netstat to identify active external connections."""
        connections = []
        try:
            result = subprocess.run(['netstat', '-ano', '-p', 'tcp'], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            lines = result.stdout.split('\n')
            for line in lines:
                if 'ESTABLISHED' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        local_addr = parts[1]
                        foreign_addr = parts[2]
                        state = parts[3]
                        pid = parts[4]
                        
                        # Filter out localhost
                        if not foreign_addr.startswith('127.0.0.1') and not foreign_addr.startswith('[::1]'):
                            connections.append({
                                'local': local_addr,
                                'foreign': foreign_addr,
                                'state': state,
                                'pid': pid
                            })
        except Exception:
            pass
            
        return connections
