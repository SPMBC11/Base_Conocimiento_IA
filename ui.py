# filename: ui.py
"""
Módulo de Interfaz de Usuario para Sistema Experto de Diagnóstico
Basado en arquitectura modular y validaciones robustas
"""

import json
from typing import List, Set, Dict
from proyecto_inferencia import MotorInferencia


class InterfazDiagnostico:
    """Interfaz profesional para el sistema experto médico."""
    
    def __init__(self, ruta_kb: str):
        """
        Inicializa la interfaz.
        
        Args:
            ruta_kb: Ruta al archivo JSON de la base de conocimiento
        """
        self.motor = MotorInferencia(ruta_kb)
        self.ruta_kb = ruta_kb
        self._cargar_metadatos()
        
    def _cargar_metadatos(self) -> None:
        """Carga catálogo de hechos y diagnósticos de la KB."""
        try:
            with open(self.ruta_kb, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            self.catalogo_hechos = set(datos.get('catalogo_hechos', []))
            self.diagnosticos = set(datos.get('diagnosticos', []))
        except Exception as e:
            print(f"Error al cargar metadatos: {e}")
            self.catalogo_hechos = set()
            self.diagnosticos = set()
    
    def validar_sintomas(self, sintomas: List[str]) -> bool:
        """
        Valida que los síntomas existan en el catálogo.
        
        Args:
            sintomas: Lista de síntomas a validar
            
        Returns:
            True si todos los síntomas son válidos
        """
        invalidos = [s for s in sintomas if s not in self.catalogo_hechos]
        if invalidos:
            print(f"⚠️  Síntomas no reconocidos: {invalidos}")
            return False
        return True
    
    def validar_objetivo(self, objetivo: str) -> bool:
        """
        Valida que el objetivo sea un diagnóstico conocido.
        
        Args:
            objetivo: Diagnóstico a verificar
            
        Returns:
            True si el objetivo es válido
        """
        if objetivo not in self.diagnosticos:
            print(f"⚠️  Diagnóstico no reconocido: {objetivo}")
            print(f"   Diagnósticos disponibles: {sorted(self.diagnosticos)}")
            return False
        return True
    
    def ejecutar_consulta(self, sintomas: List[str], objetivo: str) -> Dict:
        """
        Ejecuta la inferencia completa con validaciones.
        
        Args:
            sintomas: Lista de síntomas iniciales
            objetivo: Diagnóstico a verificar
            
        Returns:
            Diccionario con resultado e información detallada
        """
        print(f"\n{'='*70}")
        print(f"SISTEMA EXPERTO DE DIAGNÓSTICO MÉDICO")
        print(f"{'='*70}\n")
        
        # Validaciones previas
        if not self.validar_sintomas(sintomas):
            return {"encontrado": False, "error": "Síntomas inválidos"}
        
        if not self.validar_objetivo(objetivo):
            return {"encontrado": False, "error": "Objetivo inválido"}
        
        # Ejecutar inferencia
        print(f"📋 Síntomas iniciales: {', '.join(sintomas)}")
        print(f"🔍 Objetivo: {objetivo}")
        print(f"\n⏳ Procesando inferencia...")
        
        resultado = self.motor.ejecutar_inferencia(sintomas, objetivo)
        
        # Mostrar resultado
        self._mostrar_resultado(resultado, objetivo)
        
        return resultado
    
    def _mostrar_resultado(self, resultado: Dict, objetivo: str) -> None:
        """
        Muestra el resultado con formato profesional y colores semánticos.
        
        Args:
            resultado: Diccionario de resultado de inferencia
            objetivo: Diagnóstico buscado
        """
        print(f"\n{'='*70}")
        
        if resultado['encontrado']:
            print(f"✅ RESULTADO: POSITIVO")
            print(f"   El diagnóstico '{objetivo}' es CONSECUENCIA LÓGICA de los síntomas")
        else:
            print(f"❌ RESULTADO: NEGATIVO")
            print(f"   El diagnóstico '{objetivo}' NO se puede inferir")
        
        print(f"{'='*70}\n")
        
        # Estadísticas
        print(f"📊 ESTADÍSTICAS:")
        print(f"   • Reglas activadas: {resultado['reglas_activadas']}")
        print(f"   • Pasos de inferencia: {resultado['pasos_inferencia']}")
        print(f"   • Hechos derivados: {len(resultado['memoria_final'])}")
        
        # Traza de explicación
        print(f"\n📍 TRAZA DE EXPLICACIÓN (paso a paso):")
        if resultado['traza']:
            for i, regla in enumerate(resultado['traza'], 1):
                antecedentes_str = ', '.join(sorted(regla.antecedentes))
                print(f"   Paso {i}: {antecedentes_str} → {regla.consecuente}")
                print(f"           Regla: {regla.id_regla}")
        else:
            print(f"   (No se aplicaron reglas)")
        
        # Memoria de trabajo
        print(f"\n💾 MEMORIA DE TRABAJO FINAL ({len(resultado['memoria_final'])} hechos):")
        hechos_ordenados = sorted(resultado['memoria_final'])
        for i, hecho in enumerate(hechos_ordenados, 1):
            print(f"   {i:2d}. {hecho}")
    
    def generar_arbol_inferencia(self, resultado: Dict, objetivo: str) -> None:
        """
        Genera reporte textual de la cadena de inferencia.
        
        Args:
            resultado: Diccionario de resultado de inferencia
            objetivo: Diagnóstico verificado
        """
        if not resultado['traza']:
            print("No hay traza para visualizar")
            return
        
        print(f"\n{'='*70}")
        print(f"CADENA DE INFERENCIA PARA: {objetivo}")
        print(f"{'='*70}\n")
        
        for i, regla in enumerate(resultado['traza'], 1):
            antecedentes = sorted(regla.antecedentes)
            print(f"Paso {i}:")
            print(f"  SI se cumplen: {', '.join(antecedentes)}")
            print(f"  ENTONCES derivamos: {regla.consecuente}")
            print()


def menu_interactivo() -> None:
    """Interfaz interactiva del usuario en línea de comandos."""
    
    interfaz = InterfazDiagnostico("base_conocimiento.json")
    
    while True:
        print("\n" + "="*70)
        print("MENÚ PRINCIPAL")
        print("="*70)
        print("1. Ejecutar diagnóstico")
        print("2. Ver síntomas disponibles")
        print("3. Ver diagnósticos disponibles")
        print("4. Casos de prueba predefinidos")
        print("5. Salir")
        
        opcion = input("\nSeleccione opción (1-5): ").strip()
        
        if opcion == "1":
            _ejecutar_diagnostico(interfaz)
        elif opcion == "2":
            _mostrar_sintomas(interfaz)
        elif opcion == "3":
            _mostrar_diagnosticos(interfaz)
        elif opcion == "4":
            _casos_prueba(interfaz)
        elif opcion == "5":
            print("👋 Gracias por usar el Sistema Experto de Diagnóstico")
            break
        else:
            print("⚠️  Opción no válida")


def _ejecutar_diagnostico(interfaz: InterfazDiagnostico) -> None:
    """Ejecuta diagnóstico interactivo."""
    print("\n--- Ingrese síntomas (separados por comas) ---")
    sintomas_str = input("Síntomas: ").strip()
    sintomas = [s.strip() for s in sintomas_str.split(',')]
    
    print("\n--- Ingrese diagnóstico a verificar ---")
    objetivo = input("Diagnóstico: ").strip()
    
    resultado = interfaz.ejecutar_consulta(sintomas, objetivo)
    
    if resultado['encontrado']:
        visualizar = input("\n¿Mostrar cadena de inferencia? (s/n): ").lower()
        if visualizar == 's':
            interfaz.generar_arbol_inferencia(resultado, objetivo)


def _mostrar_sintomas(interfaz: InterfazDiagnostico) -> None:
    """Muestra catálogo de síntomas disponibles."""
    print("\n" + "="*70)
    print("SÍNTOMAS DISPONIBLES")
    print("="*70)
    for i, sintoma in enumerate(sorted(interfaz.catalogo_hechos), 1):
        print(f"{i:3d}. {sintoma}")


def _mostrar_diagnosticos(interfaz: InterfazDiagnostico) -> None:
    """Muestra diagnósticos disponibles."""
    print("\n" + "="*70)
    print("DIAGNÓSTICOS DISPONIBLES")
    print("="*70)
    for i, diag in enumerate(sorted(interfaz.diagnosticos), 1):
        print(f"{i:3d}. {diag}")


def _casos_prueba(interfaz: InterfazDiagnostico) -> None:
    """Ejecuta casos de prueba predefinidos."""
    casos = [
        (["Fiebre", "Tos", "Dificultad_Respiratoria"], "Neumonia"),
        (["Fiebre", "Tos"], "Resfriado_Comun"),
        (["Sed_Excesiva", "Miccion_Frecuente", "Fatiga"], "Diabetes_Tipo_1"),
        (["Rigidez_Cuello", "Fiebre"], "Meningitis_Bacteriana"),
        (["Fiebre", "Escalofrios", "Sudoracion"], "Sepsis"),
    ]
    
    print("\n" + "="*70)
    print("CASOS DE PRUEBA PREDEFINIDOS")
    print("="*70)
    
    for i, (sintomas, objetivo) in enumerate(casos, 1):
        print(f"\n▶ Caso {i}: {objetivo}")
        resultado = interfaz.ejecutar_consulta(sintomas, objetivo)


if __name__ == "__main__":
    menu_interactivo()
    """Interfaz profesional para el sistema experto médico."""
    
    def __init__(self, ruta_kb: str):
        """
        Inicializa la interfaz.
        
        Args:
            ruta_kb: Ruta al archivo JSON de la base de conocimiento
        """
        self.motor = MotorInferencia(ruta_kb)
        self.ruta_kb = ruta_kb
        self._cargar_metadatos()
        
    def _cargar_metadatos(self) -> None:
        """Carga catálogo de hechos y diagnósticos de la KB."""
        try:
            with open(self.ruta_kb, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            self.catalogo_hechos = set(datos.get('catalogo_hechos', []))
            self.diagnosticos = set(datos.get('diagnosticos', []))
        except Exception as e:
            print(f"Error al cargar metadatos: {e}")
            self.catalogo_hechos = set()
            self.diagnosticos = set()
    
    def validar_sintomas(self, sintomas: List[str]) -> bool:
        """
        Valida que los síntomas existan en el catálogo.
        
        Args:
            sintomas: Lista de síntomas a validar
            
        Returns:
            True si todos los síntomas son válidos
        """
        invalidos = [s for s in sintomas if s not in self.catalogo_hechos]
        if invalidos:
            print(f"⚠️  Síntomas no reconocidos: {invalidos}")
            return False
        return True
    
    def validar_objetivo(self, objetivo: str) -> bool:
        """
        Valida que el objetivo sea un diagnóstico conocido.
        
        Args:
            objetivo: Diagnóstico a verificar
            
        Returns:
            True si el objetivo es válido
        """
        if objetivo not in self.diagnosticos:
            print(f"⚠️  Diagnóstico no reconocido: {objetivo}")
            print(f"   Diagnósticos disponibles: {sorted(self.diagnosticos)}")
            return False
        return True
    
    def ejecutar_consulta(self, sintomas: List[str], objetivo: str) -> Dict:
        """
        Ejecuta la inferencia completa con validaciones.
        
        Args:
            sintomas: Lista de síntomas iniciales
            objetivo: Diagnóstico a verificar
            
        Returns:
            Diccionario con resultado e información detallada
        """
        print(f"\n{'='*70}")
        print(f"SISTEMA EXPERTO DE DIAGNÓSTICO MÉDICO")
        print(f"{'='*70}\n")
        
        # Validaciones previas
        if not self.validar_sintomas(sintomas):
            return {"encontrado": False, "error": "Síntomas inválidos"}
        
        if not self.validar_objetivo(objetivo):
            return {"encontrado": False, "error": "Objetivo inválido"}
        
        # Ejecutar inferencia
        print(f"📋 Síntomas iniciales: {', '.join(sintomas)}")
        print(f"🔍 Objetivo: {objetivo}")
        print(f"\n⏳ Procesando inferencia...")
        
        resultado = self.motor.ejecutar_inferencia(sintomas, objetivo)
        
        # Mostrar resultado
        self._mostrar_resultado(resultado, objetivo)
        
        return resultado
    
    def _mostrar_resultado(self, resultado: Dict, objetivo: str) -> None:
        """
        Muestra el resultado con formato profesional y colores semánticos.
        
        Args:
            resultado: Diccionario de resultado de inferencia
            objetivo: Diagnóstico buscado
        """
        print(f"\n{'='*70}")
        
        if resultado['encontrado']:
            print(f"✅ RESULTADO: POSITIVO")
            print(f"   El diagnóstico '{objetivo}' es CONSECUENCIA LÓGICA de los síntomas")
        else:
            print(f"❌ RESULTADO: NEGATIVO")
            print(f"   El diagnóstico '{objetivo}' NO se puede inferir")
        
        print(f"{'='*70}\n")
        
        # Estadísticas
        print(f"📊 ESTADÍSTICAS:")
        print(f"   • Reglas activadas: {resultado['reglas_activadas']}")
        print(f"   • Pasos de inferencia: {resultado['pasos_inferencia']}")
        print(f"   • Hechos derivados: {len(resultado['memoria_final'])}")
        
        # Traza de explicación
        print(f"\n📍 TRAZA DE EXPLICACIÓN (paso a paso):")
        if resultado['traza']:
            for i, regla in enumerate(resultado['traza'], 1):
                antecedentes_str = ', '.join(sorted(regla.antecedentes))
                print(f"   Paso {i}: {antecedentes_str} → {regla.consecuente}")
                print(f"           Regla: {regla.id_regla}")
        else:
            print(f"   (No se aplicaron reglas)")
        
        # Memoria de trabajo
        print(f"\n💾 MEMORIA DE TRABAJO FINAL ({len(resultado['memoria_final'])} hechos):")
        hechos_ordenados = sorted(resultado['memoria_final'])
        for i, hecho in enumerate(hechos_ordenados, 1):
            print(f"   {i:2d}. {hecho}")
    
    def generar_arbol_inferencia(self, resultado: Dict, objetivo: str) -> None:
        """
        Genera reporte textual de la cadena de inferencia.
        
        Args:
            resultado: Diccionario de resultado de inferencia
            objetivo: Diagnóstico verificado
        """
        if not resultado['traza']:
            print("No hay traza para visualizar")
            return
        
        print(f"\n{'='*70}")
        print(f"CADENA DE INFERENCIA PARA: {objetivo}")
        print(f"{'='*70}\n")
        
        for i, regla in enumerate(resultado['traza'], 1):
            antecedentes = sorted(regla.antecedentes)
            print(f"Paso {i}:")
            print(f"  SI se cumplen: {', '.join(antecedentes)}")
            print(f"  ENTONCES derivamos: {regla.consecuente}")
            print()


def menu_interactivo() -> None:
    """Interfaz interactiva del usuario en línea de comandos."""
    
    interfaz = InterfazDiagnostico("base_conocimiento.json")
    
    while True:
        print("\n" + "="*70)
        print("MENÚ PRINCIPAL")
        print("="*70)
        print("1. Ejecutar diagnóstico")
        print("2. Ver síntomas disponibles")
        print("3. Ver diagnósticos disponibles")
        print("4. Casos de prueba predefinidos")
        print("5. Salir")
        
        opcion = input("\nSeleccione opción (1-5): ").strip()
        
        if opcion == "1":
            _ejecutar_diagnostico(interfaz)
        elif opcion == "2":
            _mostrar_sintomas(interfaz)
        elif opcion == "3":
            _mostrar_diagnosticos(interfaz)
        elif opcion == "4":
            _casos_prueba(interfaz)
        elif opcion == "5":
            print("👋 Gracias por usar el Sistema Experto de Diagnóstico")
            break
        else:
            print("⚠️  Opción no válida")


def _ejecutar_diagnostico(interfaz: InterfazDiagnostico) -> None:
    """Ejecuta diagnóstico interactivo."""
    print("\n--- Ingrese síntomas (separados por comas) ---")
    sintomas_str = input("Síntomas: ").strip()
    sintomas = [s.strip() for s in sintomas_str.split(',')]
    
    print("\n--- Ingrese diagnóstico a verificar ---")
    objetivo = input("Diagnóstico: ").strip()
    
    resultado = interfaz.ejecutar_consulta(sintomas, objetivo)
    
    if resultado['encontrado']:
        visualizar = input("\n¿Generar árbol de inferencia? (s/n): ").lower()
        if visualizar == 's':
            interfaz.generar_arbol_inferencia(resultado, objetivo)


def _mostrar_sintomas(interfaz: InterfazDiagnostico) -> None:
    """Muestra catálogo de síntomas disponibles."""
    print("\n" + "="*70)
    print("SÍNTOMAS DISPONIBLES")
    print("="*70)
    for i, sintoma in enumerate(sorted(interfaz.catalogo_hechos), 1):
        print(f"{i:3d}. {sintoma}")


def _mostrar_diagnosticos(interfaz: InterfazDiagnostico) -> None:
    """Muestra diagnósticos disponibles."""
    print("\n" + "="*70)
    print("DIAGNÓSTICOS DISPONIBLES")
    print("="*70)
    for i, diag in enumerate(sorted(interfaz.diagnosticos), 1):
        print(f"{i:3d}. {diag}")


def _casos_prueba(interfaz: InterfazDiagnostico) -> None:
    """Ejecuta casos de prueba predefinidos."""
    casos = [
        (["Fiebre", "Tos", "Dificultad_Respiratoria"], "Neumonia"),
        (["Fiebre", "Tos"], "Resfriado_Comun"),
        (["Sed_Excesiva", "Miccion_Frecuente", "Fatiga"], "Diabetes_Tipo_1"),
        (["Rigidez_Cuello", "Fiebre"], "Meningitis_Bacteriana"),
        (["Fiebre", "Escalofrios", "Sudoracion"], "Sepsis"),
    ]
    
    print("\n" + "="*70)
    print("CASOS DE PRUEBA PREDEFINIDOS")
    print("="*70)
    
    for i, (sintomas, objetivo) in enumerate(casos, 1):
        print(f"\n▶ Caso {i}: {objetivo}")
        resultado = interfaz.ejecutar_consulta(sintomas, objetivo)


if __name__ == "__main__":
    menu_interactivo()
