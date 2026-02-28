from flask import Flask, request, Request
from config_generator import generate
from cfpackages.logger_formatter import get_logger
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import re
import html

get_logger('werkzeug')
logger = get_logger("HttpServer")
logger.propagate = False

class HttpServer:
    def __init__(self, local_ip: str, http_port: int = 8000, device_uuid: str = "uuid:Python-DMR-chengfeng3012",
                 displayName: str = "Chengfeng3012's TV", manuFacturer: str = "chengfeng3012", modelName: str = "Chengfeng3012's TV",
                 config_path: str = "config.json"
        ):
        self.local_ip = local_ip
        self.http_port = http_port
        self.device_uuid = device_uuid

        config = generate(
            self.local_ip, self.http_port, self.device_uuid,
            displayName, manuFacturer, modelName, path=config_path
        )
        self.device_description = config["device"]
        self.avtransport_scpd = config["avtransport"]
        self.connection_manager_scpd = config["connection_manager"]
        self.rendering_control_scpd = config["rendering_control"]

        self.app = Flask(__name__)
        self._configure_flask_logging()
        self._register_routes()
        self.logger = logger

    def extract_current_uri(self, data):
        try:
            data_without_declaration = re.sub(r'<\?xml[^>]*\?>', '', data, flags=re.IGNORECASE)
            root = ET.fromstring(data_without_declaration)
            
            namespaces = {
                's': 'http://schemas.xmlsoap.org/soap/envelope/',
                'u': 'urn:schemas-upnp-org:service:AVTransport:1'
            }
            
            current_uri_elem = root.find('.//u:CurrentURI', namespaces)
            if current_uri_elem is not None and current_uri_elem.text:
                return current_uri_elem.text
        
        except ET.ParseError as e:
            logger.error(f"Can't parse XML: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        
        try:
            match = re.search(r'<CurrentURI[^>]*>(.*?)</CurrentURI>', data, re.DOTALL)
            if match:
                extracted_uri = match.group(1)
                decoded_uri = html.unescape(extracted_uri)
                return decoded_uri
        except Exception as e:
            logger.error(f"正则表达式提取错误: {e}")
        
        return None

    def extract_metadata(self, data):
        try:
            data_without_declaration = re.sub(r'<\?xml[^>]*\?>', '', data, flags=re.IGNORECASE)
            root = ET.fromstring(data_without_declaration)
            
            namespaces = {
                's': 'http://schemas.xmlsoap.org/soap/envelope/',
                'u': 'urn:schemas-upnp-org:service:AVTransport:1'
            }
            
            metadata_elem = root.find('.//u:CurrentURIMetaData', namespaces)
            if metadata_elem is not None and metadata_elem.text:
                metadata_text = metadata_elem.text
                decoded_metadata = html.unescape(metadata_text)
                return decoded_metadata
        
        except Exception as e:
            logger.error(f"Can't extract metadata: {e}")
            try:
                match = re.search(r'<CurrentURIMetaData[^>]*>(.*?)</CurrentURIMetaData>', 
                                data, re.DOTALL)
                if match:
                    extracted_metadata = match.group(1)
                    decoded_metadata = html.unescape(extracted_metadata)
                    return decoded_metadata
            except Exception as e2:
                logger.error(f"Unexpected error: {e2}")
        
        return None
    
    def _configure_flask_logging(self):
        self.app.logger.handlers = []
        self.app.logger = logger

    def _register_routes(self):
        @self.app.route("/")
        def root():
            return self.device_description, 200, {"Content-Type": "text/xml"}

        @self.app.route("/description.xml")
        def description_file():
            return self.device_description, 200, {"Content-Type": "text/xml"}
        
        @self.app.route("/service/AVTransport/scpd.xml")
        def avtransport_file():
            return self.avtransport_scpd, 200, {"Content-Type": "text/xml"}

        @self.app.route("/service/ConnectionManager/scpd.xml")
        def connection_manager_file():
            return self.connection_manager_scpd, 200, {"Content-Type": "text/xml"}
        
        @self.app.route("/service/RenderingControl/scpd.xml")
        def rendering_control_file():
            return self.rendering_control_scpd, 200, {"Content-Type": "text/xml"}
        
        @self.app.route("/upnp/control/AVTransport", methods=["GET", "POST"])
        def control_avtransport():
            data = request.data.decode()
            current_uri = self.extract_current_uri(data)
        
            if not current_uri:
                return "<html><body>Error: Could not extract CurrentURI</body></html>", 500, {"Content-Type": "text/html"}

            if self.local_ip in current_uri:
                current_uri = current_uri.replace(self.local_ip, "127.0.0.1")

            try:
                decoded_uri = unquote(current_uri)
                self.on_received_url(request, decoded_uri)
            except Exception as e:
                logger.error(f"Error reading source url: {e}")

            soap_response = """<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body><u:SetAVTransportURIResponse xmlns:u="urn:schemas-upnp-org:service:AVTransport:1"></u:SetAVTransportURIResponse></s:Body></s:Envelope>"""
            
            return soap_response, 200, {"Content-Type": "text/xml"}
        
        @self.app.route("/upnp/control/ConnectionManager", methods=["GET", "POST"])
        def control_connection_manager():
            data = request.data.decode()

            try:
                root = ET.fromstring(data)
                ns = {"s": "http://schemas.xmlsoap.org/soap/envelope/",
                      "u": "urn:schemas-upnp-org:service:ConnectionManager:1"}
                action = root.find(".//u:GetProtocolInfo", ns)

                if action is not None:
                    soap_response = """<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body><u:GetProtocolInfoResponse xmlns:u="urn:schemas-upnp-org:service:ConnectionManager:1"><Source>*</Source><Sink></Sink></u:GetProtocolInfoResponse></s:Body></s:Envelope>"""
                    return soap_response, 200, {"Content-Type": "text/xml"}
            except Exception as e:
                logger.error(f"Error processing ConnectionManager request: {e}")

            soap_response = """<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body><u:GetProtocolInfoResponse xmlns:u="urn:schemas-upnp-org:service:ConnectionManager:1"><Source>*</Source><Sink></Sink></u:GetProtocolInfoResponse></s:Body></s:Envelope>"""
            return soap_response, 200, {"Content-Type": "text/xml"}

        @self.app.route("/upnp/control/RenderingControl", methods=["GET", "POST"])
        def control_rendering_control():
            soap_response = """<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body><u:GetVolumeResponse xmlns:u="urn:schemas-upnp-org:service:RenderingControl:1"><CurrentVolume>50</CurrentVolume></u:GetVolumeResponse></s:Body></s:Envelope>"""
            return soap_response, 200, {"Content-Type": "text/xml"}
    
    def run(self, debug: bool = False):
        self.app.run(host="0.0.0.0", port=self.http_port, debug=debug)
    
    def on_received_url(self, request: Request, media_url: str) -> None:
        pass
        
    

def run_http_server(local_ip: str, http_port: int = 8000, device_uuid: str = "uuid:Python-DMR-chengfeng3012",
    displayName: str = "Chengfeng3012's TV", manuFacturer: str = "chengfeng3012", modelName: str = "Chengfeng3012's TV",
    config_path: str = "config.json", debug: bool = False, httpserver_class: HttpServer = HttpServer
):
    http_server = httpserver_class(local_ip, http_port, device_uuid, displayName, manuFacturer, modelName, config_path)
    http_server.run(debug)
