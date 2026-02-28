import socket
from cfpackages.logger_formatter import get_logger

logger = get_logger(__name__)

__version__ = "0.1.0"

def compare_version(version1, version2):
    version1 = version1.split('.')
    version2 = version2.split('.')
    for i in range(max(len(version1), len(version2))):
        v1 = int(version1[i]) if i < len(version1) else 0
        v2 = int(version2[i]) if i < len(version2) else 0
        if v1 <= v2: # version1 is smaller or equal to version2
            return True
        else:
            return False

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception as e:
        logger.error(f"Can't get local ip: {str(e)}")
        return "127.0.0.1"

def find_free_port(start_port: int = 35110, host: str = "localhost") -> int:
    port = start_port
    max_port = 65535
    
    while port <= max_port:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                sock.bind((host, port))
                return port
        except OSError:
            port += 1
    raise OSError(f"No free port found starting from {start_port} on host {host}")
