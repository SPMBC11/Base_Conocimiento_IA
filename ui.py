"""
Interfaz de consola para el sistema experto de diagnostico medico.
"""

from __future__ import annotations

import json
from typing import Dict, List, Set

from proyecto_inferencia import MotorInferencia


class InterfazDiagnostico:
    """Encapsula la interaccion con el usuario y la presentacion de resultados."""

    def __init__(self, ruta_kb: str):
        self.ruta_kb = ruta_kb
        self.motor = MotorInferencia(ruta_kb)
        self.catalogo_hechos: Set[str] = set()
        self.diagnosticos: Set[str] = set()
        self._cargar_metadatos()

    def _cargar_metadatos(self) -> None:
        try:
            with open(self.ruta_kb, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except Exception as error:
            print(f"Error al cargar metadatos de la KB: {error}")
            self.catalogo_hechos = set()
            self.diagnosticos = set()
            return

        self.catalogo_hechos = set(datos.get("catalogo_hechos", []))
        self.diagnosticos = set(datos.get("diagnosticos", []))

    def validar_sintomas(self, sintomas: List[str]) -> bool:
        invalidos = [sintoma for sintoma in sintomas if sintoma not in self.catalogo_hechos]
        if invalidos:
            print(f"Sintomas no reconocidos: {', '.join(invalidos)}")
            return False
        return True

    def validar_objetivo(self, objetivo: str) -> bool:
        if objetivo not in self.diagnosticos:
            print(f"Diagnostico no reconocido: {objetivo}")
            print(f"Diagnosticos disponibles: {', '.join(sorted(self.diagnosticos))}")
            return False
        return True

    def ejecutar_consulta(self, sintomas: List[str], objetivo: str) -> Dict:
        sintomas_limpios = [sintoma.strip() for sintoma in sintomas if sintoma.strip()]

        if not sintomas_limpios:
            return {"encontrado": False, "error": "Debe ingresar al menos un sintoma"}

        if not self.validar_sintomas(sintomas_limpios):
            return {"encontrado": False, "error": "Sintomas invalidos"}

        if not self.validar_objetivo(objetivo):
            return {"encontrado": False, "error": "Objetivo invalido"}

        print("\n" + "=" * 70)
        print("SISTEMA EXPERTO DE DIAGNOSTICO MEDICO")
        print("=" * 70)
        print(f"Sintomas iniciales: {', '.join(sintomas_limpios)}")
        print(f"Objetivo: {objetivo}")
        print("\nProcesando inferencia...")

        resultado = self.motor.ejecutar_inferencia(sintomas_limpios, objetivo)
        self._mostrar_resultado(resultado, objetivo)
        return resultado

    def _mostrar_resultado(self, resultado: Dict, objetivo: str) -> None:
        print("\n" + "=" * 70)
        if resultado["encontrado"]:
            print("RESULTADO: POSITIVO")
            print(f"El diagnostico '{objetivo}' es consecuencia logica de los sintomas.")
        else:
            print("RESULTADO: NEGATIVO")
            print(f"El diagnostico '{objetivo}' no se puede inferir.")
        print("=" * 70)

        print("\nESTADISTICAS:")
        print(f"  - Reglas activadas: {resultado['reglas_activadas']}")
        print(f"  - Pasos de inferencia: {resultado['pasos_inferencia']}")
        print(f"  - Hechos en memoria final: {len(resultado['memoria_final'])}")

        print("\nTRAZA DE EXPLICACION:")
        if resultado["traza"]:
            for indice, regla in enumerate(resultado["traza"], start=1):
                antecedentes = ", ".join(sorted(regla.antecedentes))
                print(f"  Paso {indice}: {antecedentes} -> {regla.consecuente} ({regla.id_regla})")
        else:
            print("  No se activaron reglas.")

        print("\nMEMORIA DE TRABAJO FINAL:")
        for indice, hecho in enumerate(sorted(resultado["memoria_final"]), start=1):
            print(f"  {indice:02d}. {hecho}")

    def mostrar_cadena_inferencia(self, resultado: Dict, objetivo: str) -> None:
        if not resultado["traza"]:
            print("No hay reglas activadas para mostrar.")
            return

        print("\n" + "=" * 70)
        print(f"CADENA DE INFERENCIA PARA {objetivo}")
        print("=" * 70)

        for indice, regla in enumerate(resultado["traza"], start=1):
            antecedentes = ", ".join(sorted(regla.antecedentes))
            print(f"Paso {indice}: SI {antecedentes} ENTONCES {regla.consecuente}")


def menu_interactivo() -> None:
    interfaz = InterfazDiagnostico("base_conocimiento.json")

    while True:
        print("\n" + "=" * 70)
        print("MENU PRINCIPAL")
        print("=" * 70)
        print("1. Ejecutar diagnostico")
        print("2. Ver hechos disponibles")
        print("3. Ver diagnosticos disponibles")
        print("4. Ejecutar casos de prueba predefinidos")
        print("5. Salir")

        opcion = input("\nSeleccione opcion (1-5): ").strip()

        if opcion == "1":
            _ejecutar_diagnostico(interfaz)
        elif opcion == "2":
            _mostrar_hechos(interfaz)
        elif opcion == "3":
            _mostrar_diagnosticos(interfaz)
        elif opcion == "4":
            _casos_prueba(interfaz)
        elif opcion == "5":
            print("Cerrando interfaz.")
            break
        else:
            print("Opcion no valida.")


def _ejecutar_diagnostico(interfaz: InterfazDiagnostico) -> None:
    sintomas_str = input("\nIngrese sintomas separados por comas: ").strip()
    objetivo = input("Ingrese el diagnostico a verificar: ").strip()
    sintomas = [sintoma.strip() for sintoma in sintomas_str.split(",")]

    resultado = interfaz.ejecutar_consulta(sintomas, objetivo)
    if resultado.get("error"):
        print(f"Error: {resultado['error']}")
        return

    if resultado["traza"]:
        mostrar = input("\nDesea ver la cadena resumida de inferencia? (s/n): ").strip().lower()
        if mostrar == "s":
            interfaz.mostrar_cadena_inferencia(resultado, objetivo)


def _mostrar_hechos(interfaz: InterfazDiagnostico) -> None:
    print("\n" + "=" * 70)
    print("HECHOS DISPONIBLES")
    print("=" * 70)
    for indice, hecho in enumerate(sorted(interfaz.catalogo_hechos), start=1):
        print(f"{indice:03d}. {hecho}")


def _mostrar_diagnosticos(interfaz: InterfazDiagnostico) -> None:
    print("\n" + "=" * 70)
    print("DIAGNOSTICOS DISPONIBLES")
    print("=" * 70)
    for indice, diagnostico in enumerate(sorted(interfaz.diagnosticos), start=1):
        print(f"{indice:03d}. {diagnostico}")


def _casos_prueba(interfaz: InterfazDiagnostico) -> None:
    casos = [
        (["Fiebre", "Tos", "Dificultad_Respiratoria"], "Neumonia"),
        (["Fiebre", "Dolor_Muscular", "Malestar_General"], "Gripe"),
        (
            ["Sed_Excesiva", "Miccion_Frecuente", "Fatiga", "Perdida_Peso", "Hiperglucemia"],
            "Diabetes_Tipo_1",
        ),
        (["Fiebre", "Rigidez_Cuello", "Petequias"], "Meningitis_Bacteriana"),
        (
            ["Fiebre", "Escalofrios", "Sudoracion", "Hipotension", "Disfuncion_Multiorganica"],
            "Sepsis_Severa",
        ),
    ]

    for indice, (sintomas, objetivo) in enumerate(casos, start=1):
        print(f"\nCaso {indice}: {objetivo}")
        interfaz.ejecutar_consulta(sintomas, objetivo)


if __name__ == "__main__":
    menu_interactivo()
