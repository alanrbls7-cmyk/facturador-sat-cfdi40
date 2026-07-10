"""PAC (Proveedor Autorizado de Certificación) client implementations.

Supports Finkok (SOAP) and Facturama (REST).
"""
import re
import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass
from xml.sax.saxutils import escape

import httpx

TIMEOUT = 60  # seconds


@dataclass
class PacResponse:
    success: bool
    uuid: str = ""
    xml: str = ""
    error: str = ""


class PacClient(ABC):
    """Abstract PAC client interface."""

    def __init__(self, username: str = "", password: str = ""):
        self.username = username
        self.password = password

    @abstractmethod
    def stamp(self, xml_string: str) -> PacResponse:
        """Send invoice XML to PAC for digital stamp (timbre)."""
        ...

    @abstractmethod
    def cancel(self, uuid: str, rfc: str, csd_password: str) -> bool:
        """Cancel a previously stamped CFDI."""
        ...

    def test_connection(self) -> str:
        """Test PAC connectivity."""
        return "Conexión OK"


class FinkokClient(PacClient):
    """Finkok SOAP-based PAC implementation."""

    STAMP_URL = "https://facturacion.finkok.com/servicios/soap/stamp"
    CANCEL_URL = "https://facturacion.finkok.com/servicios/soap/cancel"
    SANDBOX_STAMP_URL = "https://facturacion.finkok.com/servicios/soap/stamp"

    def _build_soap_envelope(self, operation: str, body_xml: str) -> str:
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
               xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
               xmlns:xsd="http://www.w3.org/2001/XMLSchema">
  <soap:Body>
    <{operation}>
      {body_xml}
    </{operation}>
  </soap:Body>
</soap:Envelope>"""

    def stamp(self, xml_string: str) -> PacResponse:
        """Stamp via Finkok SOAP API."""
        body = f"""
      <username>{escape(self.username)}</username>
      <password>{escape(self.password)}</password>
      <xml>{escape(xml_string)}</xml>"""

        envelope = self._build_soap_envelope("stamp", body)

        try:
            response = httpx.post(
                self.STAMP_URL,
                content=envelope,
                headers={"Content-Type": "text/xml; charset=utf-8"},
                timeout=TIMEOUT,
            )
            response.raise_for_status()
            return self._parse_stamp_response(response.text)
        except httpx.TimeoutException:
            return PacResponse(success=False, error="Timeout: el PAC no respondió. Intenta de nuevo.")
        except httpx.HTTPError as e:
            return PacResponse(success=False, error=f"Error HTTP: {e}")

    def _parse_stamp_response(self, soap_xml: str) -> PacResponse:
        """Parse Finkok SOAP stamp response."""
        # Check for errors
        error_match = re.search(r'<error>([^<]+)</error>', soap_xml)
        if error_match:
            error_msg = error_match.group(1)
            # Map common error codes
            error_map = {
                "307": "El CFDI ya fue timbrado previamente.",
                "301": "Error en la estructura del XML.",
                "302": "Error en el schema del CFDI. Validación XSD fallida.",
                "303": "El UUID ya existe (duplicado).",
                "304": "El certificado del emisor no es válido o está vencido.",
                "305": "El RFC del emisor no coincide con el certificado.",
            }
            for code, msg in error_map.items():
                if code in error_msg:
                    return PacResponse(success=False, error=msg)
            return PacResponse(success=False, error=f"Error del PAC: {error_msg}")

        # Success: extract UUID and TimbreFiscalDigital
        uuid_match = re.search(
            r'<UUID[^>]*>([a-fA-F0-9\-]{36})</UUID>',
            soap_xml,
        )
        if not uuid_match:
            # Try alternate patterns
            uuid_match = re.search(
                r'UUID="([a-fA-F0-9\-]{36})"',
                soap_xml,
            )
        if not uuid_match:
            uuid_match = re.search(
                r'([a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12})',
                soap_xml,
            )

        uuid = uuid_match.group(1) if uuid_match else ""

        # Extract the stamped XML (the TimbreFiscalDigital is embedded)
        xml_match = re.search(r'<xml[^>]*>(.+?)</xml>', soap_xml, re.DOTALL)
        if xml_match:
            stamped_xml = xml_match.group(1)
            # Remove CDATA if present
            stamped_xml = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', stamped_xml, flags=re.DOTALL)
        else:
            stamped_xml = soap_xml

        return PacResponse(
            success=True,
            uuid=uuid,
            xml=stamped_xml,
        )

    def cancel(self, uuid: str, rfc: str, csd_password: str) -> bool:
        """Cancel a CFDI via Finkok."""
        body = f"""
      <uuid>{escape(uuid)}</uuid>
      <rfcEmisor>{escape(rfc)}</rfcEmisor>"""

        envelope = self._build_soap_envelope("cancel", body)

        try:
            response = httpx.post(
                self.CANCEL_URL,
                content=envelope,
                headers={"Content-Type": "text/xml; charset=utf-8"},
                timeout=TIMEOUT,
            )
            return response.status_code == 200 and "<CodEstatus>" not in response.text
        except Exception:
            return False

    def test_connection(self) -> str:
        """Test Finkok connectivity."""
        try:
            response = httpx.get(
                "https://facturacion.finkok.com",
                timeout=10,
            )
            return "Conexión exitosa con Finkok" if response.status_code < 500 else "Finkok no disponible"
        except Exception:
            return "No se pudo conectar con Finkok"


class FacturamaClient(PacClient):
    """Facturama REST-based PAC implementation."""

    API_URL = "https://apisandbox.facturama.mx/api/cfdi"

    def stamp(self, xml_string: str) -> PacResponse:
        """Stamp via Facturama REST API."""
        try:
            response = httpx.post(
                self.API_URL,
                content=xml_string,
                headers={
                    "Content-Type": "application/xml",
                    "Authorization": f"Bearer {self.username}",
                },
                timeout=TIMEOUT,
            )

            if response.status_code == 200 or response.status_code == 201:
                data = response.json()
                return PacResponse(
                    success=True,
                    uuid=data.get("UUID", data.get("Id", "")),
                    xml=data.get("StampedXml", data.get("Xml", "")),
                )
            else:
                error_detail = ""
                try:
                    error_detail = response.json()
                except Exception:
                    error_detail = response.text[:500]
                return PacResponse(
                    success=False,
                    error=f"Error Facturama ({response.status_code}): {error_detail}",
                )
        except httpx.TimeoutException:
            return PacResponse(success=False, error="Timeout: el PAC no respondió.")
        except Exception as e:
            return PacResponse(success=False, error=str(e))

    def cancel(self, uuid: str, rfc: str, csd_password: str) -> bool:
        """Cancel a CFDI via Facturama."""
        try:
            response = httpx.delete(
                f"{self.API_URL}/{uuid}",
                headers={"Authorization": f"Bearer {self.username}"},
                timeout=TIMEOUT,
            )
            return response.status_code in (200, 202, 204)
        except Exception:
            return False

    def test_connection(self) -> str:
        """Test Facturama connectivity."""
        try:
            response = httpx.get(
                "https://apisandbox.facturama.mx",
                timeout=10,
            )
            return "Conexión exitosa con Facturama" if response.status_code < 500 else "Facturama no disponible"
        except Exception:
            return "No se pudo conectar con Facturama"


def get_pac_client(pac_type: str, username: str = "", password: str = "") -> PacClient:
    """Factory function to get the configured PAC client."""
    if pac_type == "facturama":
        return FacturamaClient(username, password)
    else:
        return FinkokClient(username, password)
