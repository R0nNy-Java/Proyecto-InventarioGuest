from pathlib import Path
from datetime import datetime
from io import BytesIO
import csv

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

import matplotlib.pyplot as plt

from .storage import load_products, load_movements, load_categories


def _ensure_output_path(output_path: str | Path | None, prefix: str = 'reporte') -> Path:
    now = datetime.now()
    if output_path is None:
        out_dir = Path(__file__).resolve().parent.parent / 'data'
        out_dir.mkdir(parents=True, exist_ok=True)
        return out_dir / f"{prefix}_{int(now.timestamp())}.pdf"
    else:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p


def export_stock_csv(output_path: str = None) -> str:
    """Exporta los productos a CSV y devuelve la ruta del archivo generado."""
    output_path = _ensure_output_path(output_path, prefix='stock')
    if output_path.suffix.lower() != '.csv':
        output_path = output_path.with_suffix('.csv')

    products = load_products()
    categories = load_categories()
    cat_map = {c.get('id'): c.get('nombre') for c in categories}
    keys = ['id', 'nombre', 'stock', 'precio', 'categoria']
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(keys)
        for p in products:
            writer.writerow([
                p.get('id') or p.get('codigo', ''),
                p.get('nombre') or p.get('name', ''),
                p.get('stock', 0),
                p.get('precio', 0),
                (cat_map.get(p.get('categoria')) or cat_map.get(p.get('categoria_id')) or p.get('categoria') or p.get('categoria_id') or ''),
            ])
    return str(output_path)


def _products_summary(products: list) -> dict:
    total_items = len(products)
    total_stock = sum((p.get('stock', 0) for p in products))
    total_value = sum((p.get('stock', 0) * p.get('precio', 0) for p in products))
    # map category ids to names if possible
    categories = load_categories()
    cat_map = {c.get('id'): c.get('nombre') for c in categories}
    by_category = {}
    for p in products:
        raw_cat = p.get('categoria') or p.get('categoria_id') or 'Sin categoría'
        cat = cat_map.get(raw_cat, raw_cat) or 'Sin categoría'
        by_category.setdefault(cat, 0)
        by_category[cat] += p.get('stock', 0)
    return {'total_items': total_items, 'total_stock': total_stock, 'total_value': total_value, 'by_category': by_category}


def _make_category_chart(by_category: dict) -> BytesIO:
    # Genera una figura de barras en memoria y la devuelve como BytesIO
    fig, ax = plt.subplots(figsize=(6, 3))
    cats = list(by_category.keys())
    vals = [by_category[c] for c in cats]
    ax.bar(cats, vals, color='#3498db')
    ax.set_ylabel('Stock')
    ax.set_title('Stock por categoría')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    img_buf = BytesIO()
    fig.savefig(img_buf, format='png', dpi=150)
    plt.close(fig)
    img_buf.seek(0)
    return img_buf


def generate_stock_report(output_path: str = None, include_chart: bool = True, filters: dict | None = None) -> str:
    """Genera un PDF con el stock actual, totales y (opcional) gráfico por categoría.

    filters: {'categoria': 'X'} actualmente soportado.
    Returns: ruta del PDF generado.
    """
    output_path = _ensure_output_path(output_path, prefix='reporte_stock')
    products = load_products()

    # Aplicar filtros sencillos (por id o por nombre)
    categories = load_categories()
    cat_map = {c.get('id'): c.get('nombre') for c in categories}
    name_to_id = {v: k for k, v in cat_map.items()}
    if filters:
        if 'categoria' in filters:
            f = filters['categoria']
            # si dieron nombre de categoria, convertir a id; si dieron id, usar id
            target_ids = set()
            if f in name_to_id:
                target_ids.add(name_to_id[f])
            target_ids.add(f)
            products = [p for p in products if (p.get('categoria') in target_ids) or (p.get('categoria_id') in target_ids) or ((p.get('categoria') or p.get('categoria_id')) == f)]

    summary = _products_summary(products)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    now = datetime.now()
    title_style = ParagraphStyle('title', parent=styles['Heading1'], alignment=1, textColor=colors.HexColor('#2c3e50'))
    story.append(Paragraph('Reporte de Stock', title_style))
    story.append(Spacer(1, 12))

    meta = Paragraph(f"Generado: {now.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
    story.append(meta)
    story.append(Spacer(1, 12))

    # Resumen
    story.append(Paragraph(f"Total productos: {summary['total_items']}", styles['Normal']))
    story.append(Paragraph(f"Stock total: {summary['total_stock']}", styles['Normal']))
    story.append(Paragraph(f"Valor estimado: {summary['total_value']}", styles['Normal']))
    story.append(Spacer(1, 12))

    # Tabla
    data = [['Código', 'Nombre', 'Stock', 'Precio', 'Categoría', 'Estado']]
    # preparar mapa de categorias para mostrar nombre
    categories = load_categories()
    cat_map = {c.get('id'): c.get('nombre') for c in categories}
    for p in products:
        pid = p.get('id') or p.get('codigo') or ''
        nombre = p.get('nombre') or p.get('name') or ''
        stock = p.get('stock', 0)
        precio = p.get('precio', 0)
        raw_cat = p.get('categoria') or p.get('categoria_id') or ''
        categoria = cat_map.get(raw_cat, raw_cat)
        estado = 'Disponible' if stock > 0 else 'Agotado'
        data.append([str(pid), str(nombre), str(stock), f"{precio}", str(categoria), estado])

    table = Table(data, repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (2,1), (2,-1), 'CENTER'),
        ('ALIGN', (3,1), (3,-1), 'RIGHT'),
        ('GRID', (0,0), (-1,-1), 0.4, colors.grey),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ]))

    story.append(table)
    story.append(Spacer(1, 12))

    # Gráfico
    if include_chart:
        chart_buf = _make_category_chart(summary['by_category'])
        img = Image(chart_buf, width=400, height=200)
        story.append(img)
        story.append(Spacer(1, 12))

    footer = Paragraph('Informe generado por Inventario Guest', styles['Normal'])
    story.append(footer)

    doc.build(story)
    return str(output_path)
