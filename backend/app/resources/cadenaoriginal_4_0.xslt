<?xml version="1.0" encoding="UTF-8"?>
<!-- Cadena Original XSLT for CFDI 4.0 — placeholder from SAT -->
<!-- Download the official version from: http://www.sat.gob.mx/sitio_internet/cfd/4/cadenaoriginal_4_0.xslt -->
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:cfdi="http://www.sat.gob.mx/cfd/4">
    <xsl:output method="text" encoding="UTF-8"/>
    <xsl:template match="/cfdi:Comprobante">
        <xsl:text>||</xsl:text>
        <xsl:value-of select="@Version"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Serie"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Folio"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Fecha"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@FormaPago"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@MetodoPago"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@TipoDeComprobante"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@LugarExpedicion"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Exportacion"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Moneda"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@TipoCambio"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@SubTotal"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@TotalImpuestosTrasladados"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@Total"/>
        <xsl:text>|</xsl:text>
        <xsl:value-of select="@NoCertificado"/>
        <xsl:text>||</xsl:text>
    </xsl:template>
</xsl:stylesheet>
