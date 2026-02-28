import os
os.environ["cfpackages.check_update"] = "0"

from http_server import run_http_server, HttpServer
from boardcast_server import SSDPServer
from cfpackages.logger_formatter import get_logger
from __init__ import get_local_ip, find_free_port
import threading
import signal
import time
import requests

logger = get_logger("chengfeng3012's DLNA Server")

class CustomHttpServer(HttpServer):
    def on_received_url(self, request, media_url):
        logger.info(f"Received URL: {media_url}")
        # payload = {}
        # headers = {
        #   'Connection': 'close',
        #   'Range': 'bytes=0-',
        #   'Icy-Metadata': '1',
        #   'User-Agent': 'stagefright/1.2 (Linux;Android 6.0)'
        # }

        # response = requests.request("GET", media_url, headers=headers, data=payload)

        # print(response.status_code)
        # print(response.content)

        # print(request.data.decode())

def main():
    local_ip = get_local_ip()
    http_port = find_free_port(start_port=8000, host=local_ip)
    http_address = f"http://{local_ip}:{http_port}"

    http_server_thread = threading.Thread(target=run_http_server, args=(local_ip, http_port), kwargs={"httpserver_class": CustomHttpServer})
    http_server_thread.daemon = True
    http_server_thread.start()
    logger.info(f"HTTP server started at {http_address}")

    ssdp_server = SSDPServer(http_address)
    ssdp_server.start()
    logger.info("SSDP server started")

    stop_event = threading.Event()

    def signal_handler(sig, frame):
        logger.info("Shutting down servers...")
        stop_event.set()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        while not stop_event.is_set():
            time.sleep(0.5)
    except KeyboardInterrupt:
        stop_event.set()


if __name__ == "__main__":
    logger.info("Server starting...")
    main()
