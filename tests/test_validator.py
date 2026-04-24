import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime
import csv
import io

from validator import (
    validate_csv, 
    validar_campos, 
    procesamiento_csv, 
    formato_numero, 
    calcular_tasa_exito, 
    obtener_estado_general, 
    generar_numero_referencia,
    today
)

class TestValidatorFinal(unittest.TestCase):

    # --- Pruebas de Estructura ---

    def test_validate_csv_headers(self):
        """Verifica que el validador reconozca los encabezados requeridos."""
        content = "id,nombre,email,telefono,fecha_nacimiento\n1,Diego,d@d.com,123,1990-01-01"
        is_valid, header, errors = validate_csv(content)
        self.assertTrue(is_valid)
        self.assertIn('id', header)

    # --- Pruebas de Helper Functions ---

    def test_today_exists(self):
        """Verifica que today() retorne un objeto con strftime (como datetime)."""
        self.assertTrue(hasattr(today(), 'strftime'))

    def test_formato_numero(self):
        """Verifica el formateo de miles con punto."""
        self.assertEqual(formato_numero(1250), "1.250")

    def test_calcular_tasa_exito(self):
        """Verifica el cálculo del porcentaje de éxito."""
        res = {'total_filas': 100, 'filas_validas': 95}
        self.assertEqual(calcular_tasa_exito(res), 95.0)

    def test_obtener_estado_general(self):
        """Verifica los umbrales de aprobación/rechazo."""
        self.assertEqual(obtener_estado_general({'filas_invalidas': 0, 'total_filas': 10}), "APROBADO")
        self.assertEqual(obtener_estado_general({'filas_invalidas': 5, 'total_filas': 10}), "RECHAZADO")

    def test_generar_numero_referencia(self):
        """Verifica la generación del número de referencia."""
        ref = generar_numero_referencia()
        self.assertTrue(ref.startswith("CSV-"))

    # --- Pruebas de Flujo Principal ---

    def test_procesamiento_csv_flujo_completo(self):
        """Verifica que el procesamiento retorne la estructura de resultados completa."""
        # Preparación de datos
        header = "id,nombre,email,telefono,fecha_nacimiento,valor,fecha\n"
        row_valida = "1,Diego Armando,d@d.com,123,1990-01-01,500,2023-01-01\n"
        row_invalida = "abc,Jo,d@d.com,123,1990-01-01,-10,2026-01-01"
        
        content = header + row_valida + row_invalida
        
        # Ejecución
        resultados = procesamiento_csv(content)
        
        # Verificaciones
        self.assertTrue(resultados['success'])
        self.assertEqual(resultados['total_filas'], 2)
        self.assertEqual(resultados['filas_validas'], 1)
        self.assertEqual(resultados['filas_invalidas'], 1)
        
        # Verificación de detalle de errores
        self.assertTrue(len(resultados['errores_detalle']) > 0)
        self.assertEqual(resultados['errores_detalle'][0]['fila'], 2)
        
        # Verificación de análisis por fila
        self.assertEqual(len(resultados['analisis_filas']), 2)
        self.assertFalse(resultados['analisis_filas'][1]['valida'])

if __name__ == '__main__':
    unittest.main()
