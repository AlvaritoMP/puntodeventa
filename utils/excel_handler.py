"""
Manejador de archivos Excel para importación/exportación
"""
import os
from typing import List, Tuple
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from database import Producto


class ExcelHandler:
    @staticmethod
    def importar_productos(filepath: str) -> Tuple[bool, str, int]:
        """
        Importa productos desde un archivo Excel.
        Compatible con formatos:
        - FINAL: División, Denom., Referencia, Cod8, Desc.Referencia, Almacén, Unidades, PVP, Precio SP, PVP cliente, Dscto, Margen, EAN
        - FINAL (2): EAN, cod 8, descripcion, PVP Cliente
        """
        try:
            print(f"[DEBUG] Abriendo archivo: {filepath}")
            wb = load_workbook(filepath, data_only=True)
            productos_importados = 0
            productos_actualizados = 0
            errores = []
            
            from modules.productos import ProductoService
            from database import get_db
            
            print(f"[DEBUG] Hojas encontradas: {wb.sheetnames}")
            
            for sheet_name in wb.sheetnames:
                print(f"[DEBUG] Procesando hoja: {sheet_name}")
                sheet = wb[sheet_name]
                
                headers_raw = []
                for cell in sheet[1]:
                    val = str(cell.value).lower().strip() if cell.value else ''
                    headers_raw.append(val)
                
                print(f"[DEBUG] Headers encontrados: {headers_raw}")
                
                col_map = {}
                for i, h in enumerate(headers_raw):
                    h_clean = h.replace('.', '').replace('_', ' ')
                    
                    if 'ean' in h:
                        col_map['ean'] = i
                    elif h in ['cod 8', 'cod8', 'codigo', 'código', 'referencia', 'ref', 'sku']:
                        col_map['sku'] = i
                    elif any(x in h for x in ['descrip', 'desc referencia', 'descreferencia', 'nombre', 'producto']):
                        col_map['descripcion'] = i
                    elif any(x in h for x in ['pvp cliente', 'pvpcliente', 'pvp cliente final', 'precio']):
                        col_map['precio'] = i
                    elif h == 'pvp' and 'precio' not in col_map:
                        col_map['precio'] = i
                    elif any(x in h for x in ['marca', 'denom', 'brand']):
                        col_map['marca'] = i
                    elif any(x in h for x in ['division', 'división', 'categoria', 'categoría']):
                        col_map['categoria'] = i
                    elif any(x in h for x in ['stock', 'unidades', 'cantidad', 'unidades finales']):
                        col_map['stock'] = i
                
                print(f"[DEBUG] Mapeo de columnas: {col_map}")
                
                if 'descripcion' not in col_map:
                    print(f"[DEBUG] Hoja {sheet_name}: No se encontró columna de descripción, saltando...")
                    continue
                
                row_count = 0
                for row in sheet.iter_rows(min_row=2, values_only=True):
                    row_count += 1
                    
                    if not row or not any(row):
                        continue
                    
                    try:
                        ean_idx = col_map.get('ean', 0)
                        ean = str(row[ean_idx] if ean_idx < len(row) and row[ean_idx] else '').strip()
                        if ean.endswith('.0'):
                            ean = ean[:-2]
                        
                        sku_idx = col_map.get('sku', 1)
                        sku = str(row[sku_idx] if sku_idx < len(row) and row[sku_idx] else '').strip()
                        if sku.endswith('.0'):
                            sku = sku[:-2]
                        
                        desc_idx = col_map.get('descripcion', 2)
                        descripcion = str(row[desc_idx] if desc_idx < len(row) and row[desc_idx] else '').strip()
                        
                        if not descripcion or descripcion.lower() == 'none':
                            continue
                        
                        precio_idx = col_map.get('precio', 3)
                        precio_raw = row[precio_idx] if precio_idx < len(row) else 0
                        try:
                            precio = float(precio_raw or 0)
                        except (ValueError, TypeError):
                            precio = 0
                        
                        marca = ''
                        if 'marca' in col_map:
                            marca_idx = col_map['marca']
                            marca = str(row[marca_idx] if marca_idx < len(row) and row[marca_idx] else '').strip()
                        
                        categoria = ''
                        if 'categoria' in col_map:
                            cat_idx = col_map['categoria']
                            categoria = str(row[cat_idx] if cat_idx < len(row) and row[cat_idx] else '').strip()
                        
                        stock = 0
                        if 'stock' in col_map:
                            stock_idx = col_map['stock']
                            stock_raw = row[stock_idx] if stock_idx < len(row) else 0
                            try:
                                stock = int(float(stock_raw or 0))
                            except (ValueError, TypeError):
                                stock = 0
                        
                        existente = None
                        if ean:
                            existente = ProductoService.buscar_por_ean(ean)
                        if not existente and sku:
                            existente = ProductoService.buscar_por_sku(sku)
                        
                        producto = Producto(
                            id=existente.id if existente else None,
                            ean=ean,
                            sku=sku,
                            descripcion=descripcion,
                            precio=precio,
                            marca=marca,
                            categoria=categoria,
                            stock=stock,
                            activo=True
                        )
                        
                        if existente:
                            success, msg = ProductoService.actualizar(producto)
                            if success:
                                productos_actualizados += 1
                            else:
                                errores.append(f"Fila {row_count}: {msg}")
                        else:
                            success, msg, pid = ProductoService.crear(producto)
                            if success:
                                productos_importados += 1
                                print(f"[DEBUG] Producto creado: {descripcion} (ID: {pid})")
                            else:
                                errores.append(f"Fila {row_count}: {msg}")
                    
                    except Exception as e:
                        errores.append(f"Fila {row_count}: {str(e)}")
                        continue
                
                print(f"[DEBUG] Hoja {sheet_name}: {row_count} filas procesadas")
            
            total = productos_importados + productos_actualizados
            print(f"[DEBUG] Total: {productos_importados} nuevos, {productos_actualizados} actualizados")
            
            if errores and len(errores) <= 5:
                print(f"[DEBUG] Errores: {errores}")
            
            msg = f"{productos_importados} productos nuevos"
            if productos_actualizados > 0:
                msg += f", {productos_actualizados} actualizados"
            
            return True, msg, total
        
        except Exception as e:
            import traceback
            print(f"[ERROR] {traceback.format_exc()}")
            return False, f"Error al importar: {str(e)}", 0
    
    @staticmethod
    def exportar_catalogo(filepath: str) -> Tuple[bool, str]:
        """Exporta el catálogo de productos a Excel"""
        try:
            from modules.productos import ProductoService
            productos = ProductoService.listar_todos()
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Catálogo"
            
            headers = ['EAN', 'SKU', 'Descripción', 'Precio', 'Marca', 'Categoría', 'Stock']
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="1a73e8", end_color="1a73e8", fill_type="solid")
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal='center')
            
            for row, prod in enumerate(productos, 2):
                ws.cell(row=row, column=1, value=prod.ean)
                ws.cell(row=row, column=2, value=prod.sku)
                ws.cell(row=row, column=3, value=prod.descripcion)
                ws.cell(row=row, column=4, value=prod.precio)
                ws.cell(row=row, column=5, value=prod.marca)
                ws.cell(row=row, column=6, value=prod.categoria)
                ws.cell(row=row, column=7, value=prod.stock)
            
            for col in ws.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column].width = adjusted_width
            
            wb.save(filepath)
            return True, "Catálogo exportado exitosamente"
        
        except Exception as e:
            return False, f"Error al exportar: {str(e)}"
    
    @staticmethod
    def exportar_ventas(filepath: str, datos: List[dict]) -> Tuple[bool, str]:
        """Exporta datos de ventas a Excel"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Ventas"
            
            headers = ['Número', 'Fecha', 'Cliente', 'DNI', 'Vendedor', 
                      'EAN', 'SKU', 'Producto', 'Cantidad', 'P. Unit.', 'Subtotal', 'Estado']
            
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="1a73e8", end_color="1a73e8", fill_type="solid")
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal='center')
            
            for row, item in enumerate(datos, 2):
                ws.cell(row=row, column=1, value=item.get('numero', ''))
                ws.cell(row=row, column=2, value=str(item.get('fecha', ''))[:19])
                ws.cell(row=row, column=3, value=item.get('cliente', ''))
                ws.cell(row=row, column=4, value=item.get('cliente_dni', ''))
                ws.cell(row=row, column=5, value=item.get('vendedor', ''))
                ws.cell(row=row, column=6, value=item.get('ean', ''))
                ws.cell(row=row, column=7, value=item.get('sku', ''))
                ws.cell(row=row, column=8, value=item.get('producto', ''))
                ws.cell(row=row, column=9, value=item.get('cantidad', 0))
                ws.cell(row=row, column=10, value=item.get('precio_unitario', 0))
                ws.cell(row=row, column=11, value=item.get('subtotal', 0))
                ws.cell(row=row, column=12, value=item.get('estado', ''))
            
            for col in ws.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column].width = adjusted_width
            
            wb.save(filepath)
            return True, "Ventas exportadas exitosamente"
        
        except Exception as e:
            return False, f"Error al exportar: {str(e)}"
