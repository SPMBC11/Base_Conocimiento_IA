# filename: main.py
"""
Punto de entrada principal del Sistema Experto de Diagnóstico Médico
Integra todos los módulos: KB, motor de inferencia e interfaz
"""

import sys
from proyecto_inferencia import MotorInferencia
from ui import InterfazDiagnostico, menu_interactivo
from kb_loader import ValidadorKB, CargadorKB
from test_engine import CasosPrueba, validar_kb


def menu_principal() -> None:
    """Menú principal del sistema."""
    
    print("\n" + "="*80)
    print(" "*15 + "SISTEMA EXPERTO DE DIAGNÓSTICO MÉDICO")
    print(" "*10 + "Introducción a la Inteligencia Artificial - PUJ")
    print("="*80)
    
    while True:
        print("\n📋 MENÚ PRINCIPAL")
        print("-" * 80)
        print("1. Interfaz interactiva (Diagnóstico)")
        print("2. Ejecutar pruebas unitarias")
        print("3. Validar Base de Conocimiento")
        print("4. Ver información del sistema")
        print("5. Salir")
        print("-" * 80)
        
        opcion = input("\nSeleccione opción (1-5): ").strip()
        
        if opcion == "1":
            _iniciar_interfaz()
        elif opcion == "2":
            _ejecutar_pruebas()
        elif opcion == "3":
            _validar_kb()
        elif opcion == "4":
            _mostrar_info()
        elif opcion == "5":
            print("\n👋 Gracias por usar el Sistema Experto")
            print("="*80 + "\n")
            break
        else:
            print("⚠️  Opción no válida. Intente de nuevo.")


def _iniciar_interfaz() -> None:
    """Inicia la interfaz interactiva de diagnóstico."""
    try:
        menu_interactivo()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operación cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error en la interfaz: {e}")


def _ejecutar_pruebas() -> None:
    """Ejecuta la suite de pruebas unitarias."""
    try:
        # Validar KB primero
        if not validar_kb():
            print("\n⚠️  No se pueden ejecutar pruebas sin una KB válida")
            return
        
        # Ejecutar casos
        casos = CasosPrueba()
        casos.ejecutar_todos()
        
        input("\n\nPresione Enter para continuar...")
        
    except Exception as e:
        print(f"\n❌ Error al ejecutar pruebas: {e}")


def _validar_kb() -> None:
    """Valida la base de conocimiento."""
    print("\n" + "="*80)
    print("VALIDADOR DE BASE DE CONOCIMIENTO")
    print("="*80)
    
    validador = ValidadorKB("base_conocimiento.json")
    es_valida, errores = validador.cargar_y_validar()
    
    if es_valida:
        print("\n✅ Base de Conocimiento VÁLIDA")
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"   • Reglas definidas: {len(validador.reglas)}")
        print(f"   • Hechos en catálogo: {len(validador.catalogo)}")
        print(f"   • Diagnósticos posibles: {len(validador.diagnosticos)}")
        print(f"   • Sin ciclos detectados: ✓")
        print(f"   • Estructura válida: ✓")
    else:
        print("\n❌ Base de Conocimiento INVÁLIDA")
        print(f"\n{len(errores)} error(es) encontrado(s):")
        for i, error in enumerate(errores, 1):
            print(f"   {i}. {error}")
    
    input("\nPresione Enter para continuar...")


def _mostrar_info() -> None:
    """Muestra información del sistema."""
    print("\n" + "="*80)
    print("INFORMACIÓN DEL SISTEMA")
    print("="*80)
    
    print("\n📚 SOBRE ESTE PROYECTO:")
    print("""
Este sistema implementa un Motor de Inferencia basado en Forward Chaining
(Encadenamiento hacia Adelante) para diagnóstico médico proposicional.

COMPONENTES:
  • proyecto_inferencia.py: Motor de inferencia con clases Regla y MotorInferencia
  • base_conocimiento.json: Base de conocimiento con 56 reglas médicas
  • ui.py: Interfaz de usuario interactiva con visualización gráfica
  • kb_loader.py: Validador de KB con detección de ciclos y anomalías
  • test_engine.py: Suite de pruebas unitarias
  • main.py: Punto de entrada integrador

CARACTERÍSTICAS:
  ✓ Forward Chaining (Punto Fijo)
  ✓ Detección de ciclos con DFS
  ✓ Traza de inferencia detallada
  ✓ Validación completa de KB
  ✓ Interfaz interactiva y amigable
  ✓ Visualización de árbol de inferencia (networkx + matplotlib)
  ✓ Casos de prueba predefinidos

DOMINIO:
  • Diagnóstico médico proposicional
  • 8+ enfermedades diferentes
  • 3+ niveles de profundidad de inferencia
  • >100 hechos posibles

UNIVERSIDAD: Pontificia Universidad Javeriana
MATERIA: Introducción a la Inteligencia Artificial
PROYECTO: Aplicativo 3
    """)
    
    print("="*80)
    input("Presione Enter para continuar...")


def main() -> int:
    """
    Función principal del programa.
    
    Returns:
        Código de salida (0 = exitoso)
    """
    try:
        menu_principal()
        return 0
    except KeyboardInterrupt:
        print("\n\n⚠️  Programa interrumpido")
        return 1
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
