"""SAT catalog codes for CFDI 4.0 — hardcoded for offline use."""
# Catálogo de Regímenes Fiscales (c_RegimenFiscal)
REGIMENES_FISCALES = {
    "601": "General de Ley Personas Morales",
    "603": "Personas Morales con Fines no Lucrativos",
    "605": "Sueldos y Salarios e Ingresos Asimilados a Salarios",
    "606": "Arrendamiento",
    "607": "Régimen de Enajenación o Adquisición de Bienes",
    "608": "Demás ingresos",
    "609": "Consolidación",
    "610": "Residentes en el Extranjero sin Establecimiento Permanente en México",
    "611": "Ingresos por Dividendos (socios y accionistas)",
    "612": "Personas Físicas con Actividades Empresariales y Profesionales",
    "614": "Ingresos por intereses",
    "615": "Régimen de los ingresos por obtención de premios",
    "616": "Sin obligaciones fiscales",
    "620": "Sociedades Cooperativas de Producción que optan por diferir sus ingresos",
    "621": "Incorporación Fiscal",
    "622": "Actividades Agrícolas, Ganaderas, Silvícolas y Pesqueras",
    "623": "Opcional para Grupos de Sociedades",
    "624": "Coordinados",
    "625": "Régimen de las Actividades Empresariales con ingresos a través de Plataformas Tecnológicas",
    "626": "Régimen Simplificado de Confianza",
}

# Catálogo de Usos del CFDI (c_UsoCFDI)
USOS_CFDI = {
    "G01": "Adquisición de mercancías",
    "G02": "Devoluciones, descuentos o bonificaciones",
    "G03": "Gastos en general",
    "I01": "Construcciones",
    "I02": "Mobiliario y equipo de oficina por inversiones",
    "I03": "Equipo de transporte",
    "I04": "Equipo de cómputo y accesorios",
    "I05": "Dados, troqueles, moldes, matrices y herramental",
    "I06": "Comunicaciones telefónicas",
    "I07": "Comunicaciones satelitales",
    "I08": "Otra maquinaria y equipo",
    "D01": "Honorarios médicos, dentales y gastos hospitalarios",
    "D02": "Gastos médicos por incapacidad o discapacidad",
    "D03": "Gastos funerales",
    "D04": "Donativos",
    "D05": "Intereses reales efectivamente pagados por créditos hipotecarios",
    "D06": "Aportaciones voluntarias al SAR",
    "D07": "Primas por seguros de gastos médicos",
    "D08": "Gastos de transportación escolar obligatoria",
    "D09": "Depósitos en cuentas para el ahorro, primas que tengan como base planes de pensiones",
    "D10": "Pagos por servicios educativos (colegiaturas)",
    "S01": "Sin efectos fiscales",
    "CP01": "Pagos",
    "CN01": "Nómina",
}

# Catálogo de Formas de Pago (c_FormaPago)
FORMAS_PAGO = {
    "01": "Efectivo",
    "02": "Cheque nominativo",
    "03": "Transferencia electrónica de fondos",
    "04": "Tarjeta de crédito",
    "05": "Monedero electrónico",
    "06": "Dinero electrónico",
    "08": "Vales de despensa",
    "12": "Dación en pago",
    "13": "Pago por subrogación",
    "14": "Pago por consignación",
    "15": "Condonación",
    "17": "Compensación",
    "23": "Novación",
    "24": "Confusión",
    "25": "Remisión de deuda",
    "26": "Prescripción o caducidad",
    "27": "A satisfacción del acreedor",
    "28": "Tarjeta de débito",
    "29": "Tarjeta de servicios",
    "30": "Aplicación de anticipos",
    "31": "Intermediario pagos",
    "99": "Por definir",
}

# Catálogo de Métodos de Pago (c_MetodoPago)
METODOS_PAGO = {
    "PUE": "Pago en una sola exhibición",
    "PPD": "Pago en parcialidades o diferido",
}

# Catálogo de Tipos de Comprobante (c_TipoDeComprobante)
TIPOS_COMPROBANTE = {
    "I": "Ingreso",
    "E": "Egreso",
    "T": "Traslado",
    "N": "Nómina",
    "P": "Pago",
}

# Catálogo de Claves de Unidad (c_ClaveUnidad) — commonly used
CLAVES_UNIDAD = {
    "E48": "Unidad de servicio",
    "H87": "Pieza",
    "ACT": "Actividad",
    "DAY": "Día",
    "HUR": "Hora",
    "KGM": "Kilogramo",
    "LTR": "Litro",
    "MTR": "Metro",
    "MTK": "Metro cuadrado",
    "WEE": "Semana",
    "MON": "Mes",
    "ANN": "Año",
}

# Claves de Productos y Servicios comunes (c_ClaveProdServ)
CLAVES_PRODUCTO_SERVICIO = {
    "85121606": "Servicios de odontología",
    "85121607": "Servicios de odontología general",
    "85121608": "Servicios de ortodoncia",
    "85121609": "Servicios de endodoncia",
    "85121610": "Servicios de periodoncia",
    "85121611": "Servicios de cirugía oral",
    "85121612": "Servicios de prostodoncia",
    "85121613": "Servicios de odontología pediátrica",
    "85121600": "Servicios médicos",
    "85121601": "Servicios de consulta médica",
    "85121602": "Servicios de cirugía",
    "85121603": "Servicios de laboratorio médico",
    "85121604": "Servicios de radiología",
    "85121605": "Servicios de hospitalización",
    "80111600": "Servicios de consultoría empresarial",
    "80101500": "Servicios de asesoría fiscal",
    "80101501": "Servicios de contabilidad",
    "80101502": "Servicios de auditoría",
    "80101503": "Servicios de asesoría financiera",
    "80111500": "Servicios de consultoría en recursos humanos",
    "81111500": "Servicios de desarrollo de software",
    "81111501": "Servicios de programación",
    "81111502": "Servicios de diseño web",
    "82111500": "Servicios de redacción y edición",
    "78111800": "Servicios de transporte de carga",
    "78111801": "Servicios de mensajería y paquetería",
    "72102900": "Servicios de mantenimiento y reparación de edificaciones",
    "72102901": "Servicios de plomería",
    "72102902": "Servicios de electricidad",
    "72102903": "Servicios de carpintería",
}


def get_regimen_nombre(codigo: str) -> str:
    return REGIMENES_FISCALES.get(codigo, codigo)


def get_uso_cfdi_nombre(codigo: str) -> str:
    return USOS_CFDI.get(codigo, codigo)


def get_forma_pago_nombre(codigo: str) -> str:
    return FORMAS_PAGO.get(codigo, codigo)
