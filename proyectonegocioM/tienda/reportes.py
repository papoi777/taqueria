"""Generadores de reportes (Excel y PDF) para el Registro de pagos.

Reciben datos simples (listas) y devuelven los bytes del archivo, así que
las vistas solo tienen que meterlos en un HttpResponse.
"""
import io

ROJO = "B22222"


def excel_bytes(titulo, columnas, filas):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = titulo[:31]
    ws.append(list(columnas))
    for celda in ws[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=ROJO)
        celda.alignment = Alignment(horizontal="center")
    for fila in filas:
        ws.append(list(fila))

    for i, _ in enumerate(columnas, start=1):
        mayor = max(len(str(c.value)) if c.value is not None else 0 for c in ws[get_column_letter(i)])
        ws.column_dimensions[get_column_letter(i)].width = min(max(mayor + 3, 10), 40)

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def pdf_bytes(titulo, columnas, filas, resumen=None):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    estilos = getSampleStyleSheet()
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm, title=titulo)

    elementos = [Paragraph("Taquería El Toro", estilos["Title"]),
                 Paragraph(titulo, estilos["Heading2"])]
    if resumen:
        elementos.append(Paragraph(resumen, estilos["Normal"]))
    elementos.append(Spacer(1, 0.4 * cm))

    datos = [list(columnas)] + [[str(v) for v in fila] for fila in filas]
    tabla = Table(datos, repeatRows=1)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + ROJO)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FBF7DC")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CFC08A")),
    ]))
    elementos.append(tabla)
    doc.build(elementos)
    return buffer.getvalue()
