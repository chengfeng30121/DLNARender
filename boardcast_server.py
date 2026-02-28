from datetime import datetime
from cfpackages.logger_formatter import get_logger
import socket
import threading
import logging
import time

logger = get_logger("SSDPServer", logging.INFO)
logger.propagate = False

class SSDPServer:
    def __init__(self, location_url, server_name="Chengfeng3012DLNA/1.0", uuid=None):
        self.location_url = location_url
        self.server_name = server_name
        self.uuid = uuid or "uuid:Python-DMR-chengfeng3012"
        self.running = False
        self.sock = None
        self.thread = None
        
        self.MCAST_GRP = "239.255.255.250"
        self.MCAST_PORT = 1900
        
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run_server)
        self.thread.daemon = True
        self.thread.start()
        logger.info("SSDP server started")
        
    def stop(self):
        self.running = False
        if self.sock:
            self.sock.close()
        if self.thread:
            self.thread.join(timeout=2.0)
        logger.info("SSDP server stopped")
        
    def _run_server(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(('', self.MCAST_PORT))
        
        mreq = socket.inet_aton(self.MCAST_GRP) + socket.inet_aton('0.0.0.0')
        self.sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        
        self.sock.settimeout(1.0)
        
        while self.running:
            try:
                data, addr = self.sock.recvfrom(1024)
                self._handle_request(data, addr)
            except socket.timeout:
                continue
            except OSError as e:
                if self.running:
                    logger.error(f"Socket error: {e}")
                break
    
    def _handle_request(self, data, addr):
        try:
            message = data.decode('utf-8')
        except UnicodeDecodeError:
            return
            
        if "M-SEARCH" in message and "ssdp:discover" in message:
            st_line = [line for line in message.split('\r\n') if line.startswith('ST:')]
            st = st_line[0].split(': ')[1] if st_line else "ssdp:all"
            
            logger.debug(f"Received M-SEARCH from {addr[0]}:{addr[1]} for {st}")
            self._send_response(addr, st)
    
    def _send_response(self, addr, st):
        response = (
            "HTTP/1.1 200 OK\r\n"
            "CACHE-CONTROL: max-age=1800\r\n"
            f"DATE: {datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')}\r\n"
            "EXT:\r\n"
            f"LOCATION: {self.location_url}\r\n"
            f"SERVER: {self.server_name}\r\n"
            f"ST: {st}\r\n"
            f"USN: {self.uuid}::{st}\r\n"
            "\r\n"
        )
        
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as resp_sock:
                resp_sock.sendto(response.encode('utf-8'), addr)
            logger.debug(f"Sent response to {addr[0]}:{addr[1]} for {st}")
        except OSError as e:
            logger.error(f"Failed to send response: {e}")

if __name__ == "__main__":
    DLNA_SERVICE_URL = "http://192.168.1.161:54235"
    
    ssdp_server = SSDPServer(
        location_url=DLNA_SERVICE_URL,
        server_name="My DLNA Server/1.0"
    )
    
    try:
        ssdp_server.start()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        ssdp_server.stop()

