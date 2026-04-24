import csv
import io
from datetime import datetime

def today():
    """Retorna la fecha actual (simulando Docassemble)"""
    return datetime.now()

def validate_csv(csv_content):
    try:
        if hasattr(csv_content, 'read'):
            csv_contentido = csv_content.read().decode('utf-8')
        else:
            csv_contentido = str(csv_content)
        
        lineas = csv_contentido.strip().split('\n')
        if len(lineas) < 2:
            return False, None, "El CSV debe tener al menos una fila de encabezados y una fila de datos."
        
        reader = csv.reader(lineas)
        header = next(reader)
        
        header_requeridos= ['id', 'nombre', 'email', 'telefono', 'fecha_nacimiento']
        missing = [h for h in header_requeridos if h not in header]
        if missing:
            return False, None, f"Columnas requeridas faltantes: {', '.join(missing)}"
        
        return True, header, []
    except Exception as e:
        return False, None, str(e)
        
def validar_campos(fila, numero_fila, headers):
    errores = []
    advertencias = []
    #

    datos = dict(zip(headers, fila))
    id_val = datos.get('id','').strip()
    if not id_val:
        errores.append(f"Fila {numero_fila}: El campo 'id' es requerido.")
    else:
        if not id_val.isdigit():
            errores.append(f"Fila {numero_fila}: El campo 'id' debe ser un número entero.")
        else:
            id_int = int(id_val)
            if id_int <= 0:
                errores.append(f"Fila {numero_fila}: El campo 'id' debe ser mayor a 0.")
            
    nombre = datos.get('nombre', '').strip()
    if not nombre:
        errores.append(f"Fila {numero_fila}: El campo 'nombre' es requerido.")
    else:
        if len(nombre) < 3:
            errores.append(f"Fila {numero_fila}: El campo 'nombre' debe tener al menos 3 caracteres.")
        
    
    valor_str = datos.get('valor', '').strip()
    if valor_str:
        try:
            valor = float(valor_str)
            if valor < 0:
                errores.append(f"Fila {numero_fila}: Valor {valor} es negativo")
            elif valor > 1000000:
                advertencias.append(f"Fila {numero_fila}: Valor {valor} supera 1,000,000 (alto)")
        except ValueError:
            errores.append(f"Fila {numero_fila}: Valor '{valor_str}' no es un número válido")
    
    fecha_str = datos.get('fecha', '').strip()
    if fecha_str:
        try:
            fecha_dt = datetime.strptime(fecha_str, '%Y-%m-%d').date()
            if fecha_dt > datetime.now().date():
                errores.append(f"Fila {numero_fila}: Fecha {fecha_str} es futura")
        except ValueError:
            errores.append(f"Fila {numero_fila}: Fecha '{fecha_str}' no tiene formato YYYY-MM-DD")
    
    return errores, advertencias

def procesamiento_csv(csv_content):
    es_valido, headers, errores_iniciales = validate_csv(csv_content)
    
    # Inicialización de resultados (asegurando pluralidad y todas las llaves requeridas)
    resultados = {
        'success': True,
        'errors': [],
        'total_filas': 0,
        'filas_validas': 0,
        'filas_invalidas': 0,
        'total_errores': 0,
        'errores_detalle': [],
        'analisis_filas': []
    }

    if not es_valido:
        resultados['success'] = False
        resultados['errors'] = [errores_iniciales] if isinstance(errores_iniciales, str) else errores_iniciales
        return resultados

    if hasattr(csv_content, 'read'):
        if hasattr(csv_content, 'seek'):
            csv_content.seek(0)
        contenido = csv_content.read().decode('utf-8')
    else:
        contenido = str(csv_content)

    lineas = contenido.strip().split('\n')
    reader = csv.reader(lineas)
    next(reader)

    for i, row in enumerate(reader, start=1):
        resultados['total_filas'] += 1
        fila_errores, fila_advertencias = validar_campos(row, i, headers)
        es_valida = len(fila_errores) == 0
        
        if es_valida:
            resultados['filas_validas'] += 1
        else:
            resultados['filas_invalidas'] += 1
            resultados['total_errores'] += len(fila_errores)
            
            for error in fila_errores:
                campo = "desconocido"
                error_l = error.lower()
                if "id" in error_l: campo = "id"
                elif "nombre" in error_l: campo = "nombre"
                elif "valor" in error_l: campo = "valor"
                elif "fecha" in error_l: campo = "fecha"
                
                resultados['errores_detalle'].append({
                    'fila': i,
                    'campo': campo,
                    'mensaje': error,
                    'valor': dict(zip(headers, row)).get(campo, '')
                })
        
        data_fila = dict(zip(headers, row))
        resultados['analisis_filas'].append({
            'numero': i,
            'valida': es_valida,
            'id': data_fila.get('id', ''),
            'nombre': data_fila.get('nombre', ''),
            'valor': data_fila.get('valor', ''),
            'fecha': data_fila.get('fecha', ''),
            'errores': fila_errores if not es_valida else []
        })
    
    return resultados

# Alias para compatibilidad con YAML
def process_csv(csv_file, nombre_reporte=None):
    return procesamiento_csv(csv_file)

def formato_numero(numero):
    """Formatea números con separadores de miles"""
    try:
        return f"{int(numero):,}".replace(",", ".")
    except:
        return str(numero)

def calcular_tasa_exito(resultados):
    """Calcula porcentaje de éxito"""
    if resultados['total_filas'] == 0:
        return 0
    return round((resultados['filas_validas'] / resultados['total_filas']) * 100, 2)

def obtener_estado_general(resultados):
    """Determina estado general del archivo"""
    if resultados['filas_invalidas'] == 0:
        return "APROBADO"
    elif resultados['filas_invalidas'] <= resultados['total_filas'] * 0.3:
        return "APROBADO PARCIALMENTE"
    else:
        return "RECHAZADO"

def generar_numero_referencia():
    """Genera un número de referencia único para el informe"""
    from random import randint
    fecha_str = today().strftime("%Y%m%d")
    random_num = randint(1000, 9999)
    return f"CSV-{fecha_str}-{random_num}"