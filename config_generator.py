from typing import Optional
from cfpackages.logger_formatter import get_logger
from __init__ import __version__, compare_version
import xml.etree.ElementTree as ET
import os
import json

logger = get_logger("Generator")
logger.propagate = False

class Generator:
    def __init__(
            self, local_ip: str, http_port: int, device_uuid: str,
            displayName: Optional[str] = "Python DLNA Receiver",
            manuFacturer: Optional[str] = "Python DLNA Project",
            modelName: Optional[str] = "Python DMR",
            major: Optional[int] = 1, minor: Optional[int] = 0
        ):
        self.local_ip = local_ip
        self.http_port = http_port
        self.device_uuid = device_uuid
        self.displayName = displayName
        self.manuFacturer = manuFacturer
        self.modelName = modelName
        self.major = str(major)
        self.minor = str(minor)
        self.version0 = f"{major}-{minor}"
        self.version1 = f"{major}.{minor}"

    def create_device_description(self):
        root = ET.Element("root", xmlns=f"urn:schemas-upnp-org:device-{self.version0}")
        specVersion = ET.SubElement(root, "specVersion")
        ET.SubElement(specVersion, "major").text = self.major
        ET.SubElement(specVersion, "minor").text = self.minor
        
        device = ET.SubElement(root, "device")
        ET.SubElement(device, "deviceType").text = "urn:schemas-upnp-org:device:MediaRenderer:1"
        ET.SubElement(device, "friendlyName").text = self.displayName
        ET.SubElement(device, "manufacturer").text = self.manuFacturer
        ET.SubElement(device, "modelName").text = self.modelName
        ET.SubElement(device, "modelNumber").text = self.version1
        ET.SubElement(device, "UDN").text = self.device_uuid
        ET.SubElement(device, "presentationURL").text = f"http://{self.local_ip}:{self.http_port}/"
        
        iconList = ET.SubElement(device, "iconList")
        icon = ET.SubElement(iconList, "icon")
        ET.SubElement(icon, "mimetype").text = "image/png"
        ET.SubElement(icon, "width").text = "32"
        ET.SubElement(icon, "height").text = "32"
        ET.SubElement(icon, "depth").text = "24"
        ET.SubElement(icon, "url").text = "/icon.png"
        
        serviceList = ET.SubElement(device, "serviceList")
        
        service = ET.SubElement(serviceList, "service")
        ET.SubElement(service, "serviceType").text = "urn:schemas-upnp-org:service:AVTransport:1"
        ET.SubElement(service, "serviceId").text = "urn:upnp-org:serviceId:AVTransport"
        ET.SubElement(service, "controlURL").text = "/upnp/control/AVTransport"
        ET.SubElement(service, "eventSubURL").text = "/upnp/event/AVTransport"
        ET.SubElement(service, "SCPDURL").text = "/service/AVTransport/scpd.xml"
        
        service = ET.SubElement(serviceList, "service")
        ET.SubElement(service, "serviceType").text = "urn:schemas-upnp-org:service:ConnectionManager:1"
        ET.SubElement(service, "serviceId").text = "urn:upnp-org:serviceId:ConnectionManager"
        ET.SubElement(service, "controlURL").text = "/upnp/control/ConnectionManager"
        ET.SubElement(service, "eventSubURL").text = "/upnp/event/ConnectionManager"
        ET.SubElement(service, "SCPDURL").text = "/service/ConnectionManager/scpd.xml"
        
        service = ET.SubElement(serviceList, "service")
        ET.SubElement(service, "serviceType").text = "urn:schemas-upnp-org:service:RenderingControl:1"
        ET.SubElement(service, "serviceId").text = "urn:upnp-org:serviceId:RenderingControl"
        ET.SubElement(service, "controlURL").text = "/upnp/control/RenderingControl"
        ET.SubElement(service, "eventSubURL").text = "/upnp/event/RenderingControl"
        ET.SubElement(service, "SCPDURL").text = "/service/RenderingControl/scpd.xml"
        
        return ET.tostring(root, encoding="unicode", method="xml")
    
    def create_avtransport_scpd(self):
        scpd = ET.Element("scpd", xmlns=f"urn:schemas-upnp-org:service-{self.version0}")
        specVersion = ET.SubElement(scpd, "specVersion")
        ET.SubElement(specVersion, "major").text = self.major
        ET.SubElement(specVersion, "minor").text = self.minor
        
        actionList = ET.SubElement(scpd, "actionList")
        setAVTransportURIAction = ET.SubElement(actionList, "action")
        ET.SubElement(setAVTransportURIAction, "name").text = "SetAVTransportURI"
        
        argumentList = ET.SubElement(setAVTransportURIAction, "argumentList")
        instanceID = ET.SubElement(argumentList, "argument")
        ET.SubElement(instanceID, "name").text = "InstanceID"
        ET.SubElement(instanceID, "direction").text = "in"
        ET.SubElement(instanceID, "relatedStateVariable").text = "A_ARG_TYPE_InstanceID"
        
        currentURI = ET.SubElement(argumentList, "argument")
        ET.SubElement(currentURI, "name").text = "CurrentURI"
        ET.SubElement(currentURI, "direction").text = "in"
        ET.SubElement(currentURI, "relatedStateVariable").text = "AVTransportURI"
        
        currentURIMetaData = ET.SubElement(argumentList, "argument")
        ET.SubElement(currentURIMetaData, "name").text = "CurrentURIMetaData"
        ET.SubElement(currentURIMetaData, "direction").text = "in"
        ET.SubElement(currentURIMetaData, "relatedStateVariable").text = "AVTransportURIMetaData"
        
        serviceStateTable = ET.SubElement(scpd, "serviceStateTable")
        avTransportURI = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(avTransportURI, "name").text = "AVTransportURI"
        ET.SubElement(avTransportURI, "dataType").text = "string"
        
        avTransportURIMetaData = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(avTransportURIMetaData, "name").text = "AVTransportURIMetaData"
        ET.SubElement(avTransportURIMetaData, "dataType").text = "string"
        
        instanceIDVar = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(instanceIDVar, "name").text = "A_ARG_TYPE_InstanceID"
        ET.SubElement(instanceIDVar, "dataType").text = "ui4"
        
        return ET.tostring(scpd, encoding="unicode", method="xml")
    
    def create_connection_manager_scpd(self):
        scpd = ET.Element("scpd", xmlns=f"urn:schemas-upnp-org:service-{self.version0}")
        specVersion = ET.SubElement(scpd, "specVersion")
        ET.SubElement(specVersion, "major").text = self.major
        ET.SubElement(specVersion, "minor").text = self.minor
        
        actionList = ET.SubElement(scpd, "actionList")
        action = ET.SubElement(actionList, "action")
        ET.SubElement(action, "name").text = "GetProtocolInfo"
        
        argumentList = ET.SubElement(action, "argumentList")
        source = ET.SubElement(argumentList, "argument")
        ET.SubElement(source, "name").text = "Source"
        ET.SubElement(source, "direction").text = "out"
        ET.SubElement(source, "relatedStateVariable").text = "SourceProtocolInfo"
        
        sink = ET.SubElement(argumentList, "argument")
        ET.SubElement(sink, "name").text = "Sink"
        ET.SubElement(sink, "direction").text = "out"
        ET.SubElement(sink, "relatedStateVariable").text = "SinkProtocolInfo"
        
        serviceStateTable = ET.SubElement(scpd, "serviceStateTable")
        sourceProtocolInfo = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(sourceProtocolInfo, "name").text = "SourceProtocolInfo"
        ET.SubElement(sourceProtocolInfo, "dataType").text = "string"
        
        sinkProtocolInfo = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(sinkProtocolInfo, "name").text = "SinkProtocolInfo"
        ET.SubElement(sinkProtocolInfo, "dataType").text = "string"
        
        return ET.tostring(scpd, encoding="unicode", method="xml")
    
    def create_rendering_control_scpd(self):
        scpd = ET.Element("scpd", xmlns=f"urn:schemas-upnp-org:service-{self.version0}")
        specVersion = ET.SubElement(scpd, "specVersion")
        ET.SubElement(specVersion, "major").text = self.major
        ET.SubElement(specVersion, "minor").text = self.minor
        
        actionList = ET.SubElement(scpd, "actionList")
        action = ET.SubElement(actionList, "action")
        ET.SubElement(action, "name").text = "GetVolume"
        
        argumentList = ET.SubElement(action, "argumentList")
        instanceID = ET.SubElement(argumentList, "argument")
        ET.SubElement(instanceID, "name").text = "InstanceID"
        ET.SubElement(instanceID, "direction").text = "in"
        ET.SubElement(instanceID, "relatedStateVariable").text = "A_ARG_TYPE_InstanceID"
        
        channel = ET.SubElement(argumentList, "argument")
        ET.SubElement(channel, "name").text = "Channel"
        ET.SubElement(channel, "direction").text = "in"
        ET.SubElement(channel, "relatedStateVariable").text = "A_ARG_TYPE_Channel"
        
        currentVolume = ET.SubElement(argumentList, "argument")
        ET.SubElement(currentVolume, "name").text = "CurrentVolume"
        ET.SubElement(currentVolume, "direction").text = "out"
        ET.SubElement(currentVolume, "relatedStateVariable").text = "Volume"
        
        serviceStateTable = ET.SubElement(scpd, "serviceStateTable")
        volume = ET.SubElement(serviceStateTable, "stateVariable", sendEvents="yes")
        ET.SubElement(volume, "name").text = "Volume"
        ET.SubElement(volume, "dataType").text = "ui2"
        allowedValueRange = ET.SubElement(volume, "allowedValueRange")
        ET.SubElement(allowedValueRange, "minimum").text = "0"
        ET.SubElement(allowedValueRange, "maximum").text = "100"
        ET.SubElement(allowedValueRange, "step").text = "1"
        
        return ET.tostring(scpd, encoding="unicode", method="xml")

def generate(
        local_ip: Optional[str] = None, http_port: Optional[int] = None, device_uuid: Optional[str] = None,
        displayName: Optional[str] = "Python DLNA Receiver",
        manuFacturer: Optional[str] = "Python DLNA Project",
        modelName: Optional[str] = "Python DMR",
        major: Optional[int] = 1, minor: Optional[int] = 0,
        path: Optional[str] = None, mode: Optional[int] = None
    ) -> dict:
    """
    mode: 0: read
          1: save
          2: read and save
          None: non-file
    """
    if path and mode is None:
        mode = 2
    if path and mode in (0, 2):
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                content = json.loads(content)
                if not content["DLNARENDER_Version"]:
                    raise Exception() # get out of the try block
                if not compare_version(content["DLNARENDER_Version"], __version__):
                    logger.warning(f"`{path}` is not compatible with current version.")
                return {
                    "device": content["device"],
                    "avtransport": content["avtransport"],
                    "connection_manager": content["connection_manager"],
                    "rendering_control": content["rendering_control"]
                }
            except:
                logger.warning(f"`{path}` is not a valid config file.")
        else:
            logger.warning(f"`{path}` is not readable file.")
    
    kwargs = {}
    for arg in ("local_ip", "http_port", "device_uuid", "displayName", "manuFacturer", "modelName", "major", "minor"):
        if locals()[arg]:
            kwargs[arg] = locals()[arg]

    generator = Generator(**kwargs)

    config = {
        "device": generator.create_device_description(),
        "avtransport": generator.create_avtransport_scpd(),
        "connection_manager": generator.create_connection_manager_scpd(),
        "rendering_control": generator.create_rendering_control_scpd(),
        "DLNARENDER_Version": __version__
    }
    
    if mode in (1, 2):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps(config, ensure_ascii=False))
        except:
            logger.warning("Writing config file failed.")
    
    del config["DLNA_RENDER"]
    return config
