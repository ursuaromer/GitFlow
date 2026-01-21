"""
Módulo para generar boletas en PDF con ReportLab
"""
# CORRIGIENDO BUGS EN LA GENERACIÓN DE BOLETAS
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime


class GeneradorBoleta:
    def __init__(self, nombre_archivo="boleta.pdf"):
        self.nombre_archivo = nombre_archivo
        self.styles = getSampleStyleSheet()
        self._crear_estilos()

    def _crear_estilos(self):
        """Crea estilos personalizados para la boleta"""
        self.styles.add(ParagraphStyle(
            name='Titulo',
            parent=self.styles['Heading1'],
            fontSize=18,
            alignment=TA_CENTER,
            spaceAfter=10
        ))
        self.styles.add(ParagraphStyle(
            name='Subtitulo',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.grey
        ))
        self.styles.add(ParagraphStyle(
            name='InfoEmpresa',
            parent=self.styles['Normal'],
            fontSize=9,
            alignment=TA_CENTER
        ))
        self.styles.add(ParagraphStyle(
            name='Total',
            parent=self.styles['Normal'],
            fontSize=14,
            alignment=TA_RIGHT,
            fontName='Helvetica-Bold'
        ))

    def generar(self, datos_empresa, datos_cliente, items, numero_boleta=None):
        """
        Genera la boleta en PDF

        Args:
            datos_empresa: dict con nombre, direccion, telefono, ruc
            datos_cliente: dict con nombre, documento, direccion
            items: lista de dicts con descripcion, cantidad, precio_unitario
            numero_boleta: número de la boleta (opcional, se genera automático)
        """
        doc = SimpleDocTemplate(
            self.nombre_archivo,
            pagesize=letter,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )

        elementos = []

        # === ENCABEZADO DE LA EMPRESA ===
        elementos.append(Paragraph(datos_empresa.get('nombre', 'EMPRESA'), self.styles['Titulo']))
        elementos.append(Paragraph(datos_empresa.get('ruc', ''), self.styles['Subtitulo']))
        elementos.append(Paragraph(datos_empresa.get('direccion', ''), self.styles['InfoEmpresa']))
        elementos.append(Paragraph(f"Tel: {datos_empresa.get('telefono', '')}", self.styles['InfoEmpresa']))
        elementos.append(Spacer(1, 10*mm))

        # === INFORMACIÓN DE LA BOLETA ===
        if numero_boleta is None:
            numero_boleta = datetime.now().strftime("%Y%m%d%H%M%S")

        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")

        info_boleta = [
            ['BOLETA DE VENTA', ''],
            ['N°:', numero_boleta],
            ['Fecha:', fecha_actual],
        ]

        tabla_info = Table(info_boleta, colWidths=[80, 150])
        tabla_info.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (1, 0), 12),
            ('SPAN', (0, 0), (1, 0)),
            ('ALIGN', (0, 0), (1, 0), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elementos.append(tabla_info)
        elementos.append(Spacer(1, 5*mm))

        # === DATOS DEL CLIENTE ===
        datos_cliente_tabla = [
            ['Cliente:', datos_cliente.get('nombre', 'Cliente General')],
            ['Documento:', datos_cliente.get('documento', '-')],
            ['Dirección:', datos_cliente.get('direccion', '-')],
        ]

        tabla_cliente = Table(datos_cliente_tabla, colWidths=[80, 300])
        tabla_cliente.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elementos.append(tabla_cliente)
        elementos.append(Spacer(1, 8*mm))

        # === LÍNEA SEPARADORA ===
        linea = Table([['']],colWidths=[170*mm])
        linea.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.black),
        ]))
        elementos.append(linea)
        elementos.append(Spacer(1, 3*mm))

        # === TABLA DE PRODUCTOS ===
        encabezados = ['Cant.', 'Descripción', 'P. Unit.', 'Subtotal']
        datos_tabla = [encabezados]

        total = 0
        for item in items:
            cantidad = item.get('cantidad', 1)
            precio = item.get('precio_unitario', 0)
            subtotal = cantidad * precio
            total += subtotal

            datos_tabla.append([
                str(cantidad),
                item.get('descripcion', ''),
                f"${precio:.2f}",
                f"${subtotal:.2f}"
            ])

        tabla_productos = Table(datos_tabla, colWidths=[40, 250, 70, 70])
        tabla_productos.setStyle(TableStyle([
            # Encabezados
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a4a4a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),

            # Contenido
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Cantidad centrada
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),   # Precios a la derecha

            # Bordes y padding
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),

            # Filas alternadas
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        elementos.append(tabla_productos)
        elementos.append(Spacer(1, 5*mm))

        # === TOTALES ===
        tabla_totales = [
            ['', '', 'Subtotal:', f"${total:.2f}"],
            ['', '', 'IVA (0%):', f"$0.00"],
            ['', '', 'TOTAL:', f"${total:.2f}"],
        ]

        tabla_total = Table(tabla_totales, colWidths=[40, 250, 70, 70])
        tabla_total.setStyle(TableStyle([
            ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (2, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (2, -1), (-1, -1), 12),
            ('LINEABOVE', (2, -1), (-1, -1), 1, colors.black),
            ('TOPPADDING', (0, -1), (-1, -1), 10),
        ]))
        elementos.append(tabla_total)
        elementos.append(Spacer(1, 15*mm))

        # === PIE DE PÁGINA ===
        elementos.append(Paragraph("¡Gracias por su compra!", self.styles['Titulo']))
        elementos.append(Paragraph("Este documento es su comprobante de pago", self.styles['Subtitulo']))

        # Generar PDF
        doc.build(elementos)
        print(f"Boleta generada: {self.nombre_archivo}")
        return self.nombre_archivo


# === EJEMPLO DE USO ===
if __name__ == "__main__":
    # Datos de la empresa
    empresa = {
        'nombre': 'MI TIENDA S.A.',
        'ruc': 'RUC: 20123456789',
        'direccion': 'Av. Principal 123, Lima',
        'telefono': '(01) 234-5678'
    }

    # Datos del cliente
    cliente = {
        'nombre': 'Juan Pérez García',
        'documento': 'DNI: 12345678',
        'direccion': 'Calle Los Pinos 456'
    }

    # Items de la boleta
    productos = [
        {'descripcion': 'Laptop HP Pavilion 15"', 'cantidad': 1, 'precio_unitario': 899.99},
        {'descripcion': 'Mouse inalámbrico Logitech', 'cantidad': 2, 'precio_unitario': 25.50},
        {'descripcion': 'Teclado mecánico RGB', 'cantidad': 1, 'precio_unitario': 75.00},
        {'descripcion': 'Monitor LED 24" Samsung', 'cantidad': 1, 'precio_unitario': 199.99},
        {'descripcion': 'Cable HDMI 2m', 'cantidad': 3, 'precio_unitario': 12.00},
    ]

    # Generar boleta
    generador = GeneradorBoleta("mi_boleta.pdf")
    generador.generar(empresa, cliente, productos, numero_boleta="B001-00001")
