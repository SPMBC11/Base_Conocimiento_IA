# filename: test_engine.py
"""
Módulo de pruebas unitarias para el motor de inferencia
Casos de prueba predefinidos para validar el sistema
"""

from proyecto_inferencia import MotorInferencia, Regla
from kb_loader import ValidadorKB
from typing import List, Dict


class CasosPrueba:
    """Define y ejecuta casos de prueba del sistema."""
    
    def __init__(self):
        """Inicializa los casos de prueba."""
        self.motor = MotorInferencia("base_conocimiento.json")
        self.casos = self._definir_casos()
    
    def _definir_casos(self) -> List[Dict]:
        """
        Define casos de prueba del sistema.
        
        Returns:
            Lista de diccionarios con casos de prueba
        """
        return [
            {
                "nombre": "Caso 1: Diagnóstico de Neumonía",
                "sintomas": ["Fiebre", "Tos", "Dificultad_Respiratoria"],
                "objetivo": "Neumonia",
                "esperado": True,
                "descripcion": "Verifica que síntomas de neumonía lleven al diagnóstico correcto"
            },
            {
                "nombre": "Caso 2: Diagnóstico de Gripe",
                "sintomas": ["Fiebre", "Dolor_Muscular", "Malestar_General"],
                "objetivo": "Gripe",
                "esperado": True,
                "descripcion": "Verifica que síntomas de gripe se diagnostiquen correctamente"
            },
            {
                "nombre": "Caso 3: Diagnóstico de Diabetes Tipo 1",
                "sintomas": ["Sed_Excesiva", "Miccion_Frecuente", "Fatiga", 
                           "Perdida_Peso", "Hiperglucemia"],
                "objetivo": "Diabetes_Tipo_1",
                "esperado": True,
                "descripcion": "Verifica el diagnóstico de diabetes tipo 1"
            },
            {
                "nombre": "Caso 4: Objetivo inexistente",
                "sintomas": ["Fiebre", "Tos"],
                "objetivo": "Enfermedad_Inexistente",
                "esperado": False,
                "descripcion": "Verifica que no se derive un diagnóstico no existente"
            },
            {
                "nombre": "Caso 5: Síntomas insuficientes",
                "sintomas": ["Fiebre"],
                "objetivo": "Neumonia",
                "esperado": False,
                "descripcion": "Verifica que síntomas incompletos no deriven el diagnóstico"
            },
        ]
    
    def ejecutar_todos(self) -> None:
        """Ejecuta todos los casos de prueba."""
        print("\n" + "="*80)
        print("MÓDULO DE PRUEBAS - SISTEMA EXPERTO DE DIAGNÓSTICO")
        print("="*80)
        
        total = len(self.casos)
        exitosos = 0
        fallidos = 0
        
        for i, caso in enumerate(self.casos, 1):
            resultado = self._ejecutar_caso(caso, i)
            if resultado:
                exitosos += 1
            else:
                fallidos += 1
        
        # Resumen
        print("\n" + "="*80)
        print("RESUMEN DE PRUEBAS")
        print("="*80)
        print(f"Total de pruebas: {total}")
        print(f"✅ Exitosas: {exitosos}")
        print(f"❌ Fallidas: {fallidos}")
        print(f"Tasa de éxito: {(exitosos/total)*100:.1f}%")
    
    def _ejecutar_caso(self, caso: Dict, numero: int) -> bool:
        """
        Ejecuta un caso de prueba individual.
        
        Args:
            caso: Diccionario con datos del caso
            numero: Número del caso
            
        Returns:
            True si el caso pasó, False en caso contrario
        """
        print(f"\n{'-'*80}")
        print(f"Caso {numero}: {caso['nombre']}")
        print(f"{'-'*80}")
        print(f"Descripción: {caso['descripcion']}")
        print(f"Síntomas: {', '.join(caso['sintomas'])}")
        print(f"Objetivo: {caso['objetivo']}")
        print(f"Resultado esperado: {'POSITIVO' if caso['esperado'] else 'NEGATIVO'}")
        
        # Ejecutar inferencia
        resultado = self.motor.ejecutar_inferencia(
            caso['sintomas'],
            caso['objetivo']
        )
        
        # Validar resultado
        prueba_pasada = resultado['encontrado'] == caso['esperado']
        
        print(f"\nResultado obtenido: {'POSITIVO' if resultado['encontrado'] else 'NEGATIVO'}")
        print(f"Reglas activadas: {resultado['reglas_activadas']}")
        print(f"Pasos de inferencia: {resultado['pasos_inferencia']}")
        
        if prueba_pasada:
            print(f"\n✅ PRUEBA EXITOSA")
        else:
            print(f"\n❌ PRUEBA FALLIDA")
            print(f"   Se esperaba: {caso['esperado']}")
            print(f"   Se obtuvo: {resultado['encontrado']}")
        
        return prueba_pasada


def validar_kb() -> bool:
    """
    Valida la base de conocimiento antes de ejecutar pruebas.
    
    Returns:
        True si la KB es válida
    """
    print("\n" + "="*80)
    print("VALIDACIÓN DE BASE DE CONOCIMIENTO")
    print("="*80)
    
    validador = ValidadorKB("base_conocimiento.json")
    es_valida, errores = validador.cargar_y_validar()
    
    if es_valida:
        print("\n✅ Base de Conocimiento VÁLIDA")
        print(f"   • Reglas: {len(validador.reglas)}")
        print(f"   • Hechos: {len(validador.catalogo)}")
        print(f"   • Diagnósticos: {len(validador.diagnosticos)}")
        return True
    else:
        print("\n❌ Base de Conocimiento INVÁLIDA")
        print("\nErrores detectados:")
        for error in errores:
            print(f"   • {error}")
        return False


def main() -> None:
    """Función principal de pruebas."""
    
    # 1. Validar KB
    kb_valida = validar_kb()
    if not kb_valida:
        print("\n⚠️  No se pueden ejecutar pruebas sin una KB válida")
        return
    
    # 2. Ejecutar casos de prueba
    casos = CasosPrueba()
    casos.ejecutar_todos()
    
    # 3. Mensaje de finalización
    print("\n" + "="*80)
    print("Pruebas completadas")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
