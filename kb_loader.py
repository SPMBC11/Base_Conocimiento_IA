"""
Carga y validacion de la base de conocimiento.

Este modulo verifica que la KB:
- tenga la estructura JSON esperada;
- use reglas tipo Horn;
- no tenga ciclos;
- no contenga duplicados relevantes;
- no incluya islas de conocimiento.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Set, Tuple


class ValidadorKB:
    """Valida la integridad logica y estructural de la KB."""

    def __init__(self, ruta_kb: str):
        self.ruta_kb = ruta_kb
        self.kb: Dict | None = None
        self.reglas: List[Dict] = []
        self.catalogo: Set[str] = set()
        self.diagnosticos: Set[str] = set()
        self.hechos_base: Set[str] = set()
        self._catalogo_lista: List[str] = []
        self._diagnosticos_lista: List[str] = []

    def cargar_y_validar(self) -> Tuple[bool, List[str]]:
        """Carga el JSON y ejecuta todas las validaciones."""
        errores: List[str] = []

        try:
            with open(self.ruta_kb, "r", encoding="utf-8") as archivo:
                self.kb = json.load(archivo)
        except FileNotFoundError:
            return False, [f"Archivo no encontrado: {self.ruta_kb}"]
        except json.JSONDecodeError as error:
            return False, [f"JSON invalido: {error}"]

        errores.extend(self._validar_estructura())
        if errores:
            return False, errores

        self.reglas = self.kb["reglas"]
        self._catalogo_lista = self.kb["catalogo_hechos"]
        self._diagnosticos_lista = self.kb["diagnosticos"]
        self.catalogo = set(self._catalogo_lista)
        self.diagnosticos = set(self._diagnosticos_lista)

        errores.extend(self._validar_catalogos())
        errores.extend(self._validar_reglas())
        errores.extend(self._detectar_ciclos())
        errores.extend(self._validar_diagnosticos())
        errores.extend(self._validar_alcanzabilidad())

        return len(errores) == 0, errores

    def _validar_estructura(self) -> List[str]:
        errores: List[str] = []

        if not isinstance(self.kb, dict):
            return ["La KB debe ser un objeto JSON"]

        claves_requeridas = {
            "reglas": list,
            "catalogo_hechos": list,
            "diagnosticos": list,
        }

        for clave, tipo_esperado in claves_requeridas.items():
            if clave not in self.kb:
                errores.append(f"Falta la clave obligatoria '{clave}'")
            elif not isinstance(self.kb[clave], tipo_esperado):
                errores.append(f"'{clave}' debe ser de tipo {tipo_esperado.__name__}")

        return errores

    def _validar_catalogos(self) -> List[str]:
        errores: List[str] = []

        if not self._catalogo_lista:
            errores.append("catalogo_hechos no puede estar vacio")

        if not self._diagnosticos_lista:
            errores.append("diagnosticos no puede estar vacio")

        duplicados_catalogo = self._encontrar_duplicados(self._catalogo_lista)
        for hecho in duplicados_catalogo:
            errores.append(f"Hecho duplicado en catalogo_hechos: '{hecho}'")

        duplicados_diagnosticos = self._encontrar_duplicados(self._diagnosticos_lista)
        for diagnostico in duplicados_diagnosticos:
            errores.append(
                f"Diagnostico duplicado en la lista diagnosticos: '{diagnostico}'"
            )

        return errores

    def _validar_reglas(self) -> List[str]:
        errores: List[str] = []
        ids: List[str] = []

        for indice, regla in enumerate(self.reglas, start=1):
            if not isinstance(regla, dict):
                errores.append(f"Regla #{indice} no es un objeto JSON")
                continue

            id_regla = regla.get("id")
            if not isinstance(id_regla, str) or not id_regla.strip():
                errores.append(f"Regla #{indice}: 'id' debe ser un string no vacio")
                id_regla = f"REGLA_{indice}"
            ids.append(id_regla)

            antecedentes = regla.get("antecedentes")
            consecuente = regla.get("consecuente")

            if not isinstance(antecedentes, list) or not antecedentes:
                errores.append(
                    f"Regla {id_regla}: 'antecedentes' debe ser una lista no vacia"
                )
            else:
                for antecedente in antecedentes:
                    if not isinstance(antecedente, str) or not antecedente.strip():
                        errores.append(
                            f"Regla {id_regla}: antecedente invalido '{antecedente}'"
                        )
                    elif antecedente not in self.catalogo:
                        errores.append(
                            f"Regla {id_regla}: antecedente '{antecedente}' no existe en catalogo_hechos"
                        )

                duplicados_antecedentes = self._encontrar_duplicados(antecedentes)
                for antecedente in duplicados_antecedentes:
                    errores.append(
                        f"Regla {id_regla}: antecedente duplicado '{antecedente}'"
                    )

            if not isinstance(consecuente, str) or not consecuente.strip():
                errores.append(f"Regla {id_regla}: 'consecuente' debe ser un string no vacio")
            elif consecuente not in self.catalogo:
                errores.append(
                    f"Regla {id_regla}: consecuente '{consecuente}' no existe en catalogo_hechos"
                )

        for id_duplicado in self._encontrar_duplicados(ids):
            errores.append(f"Identificador de regla duplicado: '{id_duplicado}'")

        return errores

    def _detectar_ciclos(self) -> List[str]:
        """Detecta ciclos en el grafo antecedente -> consecuente."""
        errores: List[str] = []
        grafo: Dict[str, Set[str]] = defaultdict(set)

        for regla in self.reglas:
            consecuente = regla["consecuente"]
            for antecedente in regla["antecedentes"]:
                grafo[antecedente].add(consecuente)

        visitados: Set[str] = set()
        en_pila: Set[str] = set()
        ruta: List[str] = []
        ciclos_reportados: Set[Tuple[str, ...]] = set()

        def dfs(nodo: str) -> None:
            visitados.add(nodo)
            en_pila.add(nodo)
            ruta.append(nodo)

            for vecino in grafo.get(nodo, set()):
                if vecino not in visitados:
                    dfs(vecino)
                elif vecino in en_pila:
                    inicio = ruta.index(vecino)
                    ciclo = tuple(ruta[inicio:] + [vecino])
                    if ciclo not in ciclos_reportados:
                        ciclos_reportados.add(ciclo)
                        errores.append(f"Ciclo detectado: {' -> '.join(ciclo)}")

            ruta.pop()
            en_pila.remove(nodo)

        for hecho in self.catalogo:
            if hecho not in visitados:
                dfs(hecho)

        return errores

    def _validar_diagnosticos(self) -> List[str]:
        errores: List[str] = []
        consecuentes = {regla["consecuente"] for regla in self.reglas}

        for diagnostico in self.diagnosticos:
            if diagnostico not in self.catalogo:
                errores.append(
                    f"Diagnostico '{diagnostico}' no existe en catalogo_hechos"
                )
            if diagnostico not in consecuentes:
                errores.append(
                    f"Diagnostico '{diagnostico}' nunca aparece como consecuente"
                )

        return errores

    def _validar_alcanzabilidad(self) -> List[str]:
        """Valida que no haya islas y calcula hechos base alcanzables."""
        errores: List[str] = []
        consecuentes = {regla["consecuente"] for regla in self.reglas}
        self.hechos_base = self.catalogo - consecuentes

        if not self.hechos_base:
            return [
                "No existen hechos base de entrada; la KB no tiene sintomas iniciales puros"
            ]

        alcanzables = set(self.hechos_base)
        hubo_cambios = True

        while hubo_cambios:
            hubo_cambios = False
            for regla in self.reglas:
                antecedentes = set(regla["antecedentes"])
                consecuente = regla["consecuente"]
                if antecedentes.issubset(alcanzables) and consecuente not in alcanzables:
                    alcanzables.add(consecuente)
                    hubo_cambios = True

        hechos_inalcanzables = sorted(self.catalogo - alcanzables)
        for hecho in hechos_inalcanzables:
            errores.append(
                f"Hecho inalcanzable o aislado: '{hecho}' no se conecta con los hechos base"
            )

        diagnosticos_inalcanzables = sorted(self.diagnosticos - alcanzables)
        for diagnostico in diagnosticos_inalcanzables:
            errores.append(
                f"Diagnostico inalcanzable: '{diagnostico}' no puede derivarse desde sintomas base"
            )

        return errores

    @staticmethod
    def _encontrar_duplicados(items: Iterable[str]) -> List[str]:
        return sorted(item for item, cantidad in Counter(items).items() if cantidad > 1)


class CargadorKB:
    """Carga la KB y devuelve tambien la lista de errores de validacion."""

    @staticmethod
    def cargar(ruta_kb: str) -> Tuple[bool, Dict, List[str]]:
        validador = ValidadorKB(ruta_kb)
        es_valida, errores = validador.cargar_y_validar()
        return es_valida, validador.kb or {}, errores


def main() -> None:
    """Ejecuta la validacion manual de la KB."""
    print("=" * 70)
    print("VALIDADOR DE BASE DE CONOCIMIENTO")
    print("=" * 70)

    validador = ValidadorKB("base_conocimiento.json")
    es_valida, errores = validador.cargar_y_validar()

    if es_valida:
        print("\nBase de Conocimiento VALIDA")
        print(f"  - Reglas: {len(validador.reglas)}")
        print(f"  - Hechos en catalogo: {len(validador.catalogo)}")
        print(f"  - Diagnosticos: {len(validador.diagnosticos)}")
        print(f"  - Hechos base: {len(validador.hechos_base)}")
    else:
        print("\nBase de Conocimiento INVALIDA")
        print("\nErrores encontrados:")
        for indice, error in enumerate(errores, start=1):
            print(f"  {indice}. {error}")


if __name__ == "__main__":
    main()
