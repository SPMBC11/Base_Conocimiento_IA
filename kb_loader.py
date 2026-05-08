# filename: kb_loader.py
"""
Módulo de carga y validación de Base de Conocimiento
Verifica ciclos, estructura, completitud e integridad
"""

import json
from typing import Dict, Set, List, Tuple


class ValidadorKB:
    """Valida la integridad de la Base de Conocimiento."""
    
    def __init__(self, ruta_kb: str):
        """
        Inicializa el validador.
        
        Args:
            ruta_kb: Ruta al archivo JSON
        """
        self.ruta_kb = ruta_kb
        self.kb = None
        self.reglas = []
        self.catalogo = set()
        self.diagnosticos = set()
        self.grafo = {}  # Grafo de dependencias {A: {B, C}}
        
    def cargar_y_validar(self) -> Tuple[bool, List[str]]:
        """
        Carga y valida completamente la KB.
        
        Returns:
            (es_valida, lista_errores)
        """
        errores = []
        
        # 1. Cargar JSON
        try:
            with open(self.ruta_kb, 'r', encoding='utf-8') as f:
                self.kb = json.load(f)
        except FileNotFoundError:
            return False, [f"Archivo no encontrado: {self.ruta_kb}"]
        except json.JSONDecodeError as e:
            return False, [f"JSON inválido: {e}"]
        
        # 2. Validar estructura básica
        errores.extend(self._validar_estructura())
        if errores:
            return False, errores
        
        # 3. Extraer catálogos
        self.catalogo = set(self.kb.get('catalogo_hechos', []))
        self.diagnosticos = set(self.kb.get('diagnosticos', []))
        self.reglas = self.kb.get('reglas', [])
        
        # 4. Validar reglas
        errores.extend(self._validar_reglas())
        
        # 5. Detectar ciclos
        errores.extend(self._detectar_ciclos())
        
        # 6. Validar diagnósticos
        errores.extend(self._validar_diagnosticos())
        
        return len(errores) == 0, errores
    
    def _validar_estructura(self) -> List[str]:
        """Valida la estructura general del JSON."""
        errores = []
        
        if not isinstance(self.kb, dict):
            errores.append("KB debe ser un objeto JSON")
            return errores
        
        if 'reglas' not in self.kb:
            errores.append("Falta clave 'reglas' en KB")
        
        if not isinstance(self.kb.get('reglas'), list):
            errores.append("'reglas' debe ser una lista")
        
        return errores
    
    def _validar_reglas(self) -> List[str]:
        """Valida cada regla individualmente."""
        errores = []
        
        for regla in self.reglas:
            id_regla = regla.get('id', 'DESCONOCIDA')
            
            # Verificar estructura de regla
            if not isinstance(regla, dict):
                errores.append(f"Regla {id_regla} no es objeto")
                continue
            
            if 'antecedentes' not in regla:
                errores.append(f"Regla {id_regla}: falta 'antecedentes'")
            elif not isinstance(regla['antecedentes'], list):
                errores.append(f"Regla {id_regla}: 'antecedentes' debe ser lista")
            else:
                # Verificar que antecedentes existen en catálogo
                for ant in regla['antecedentes']:
                    if ant not in self.catalogo:
                        errores.append(
                            f"Regla {id_regla}: antecedente '{ant}' no en catálogo"
                        )
            
            if 'consecuente' not in regla:
                errores.append(f"Regla {id_regla}: falta 'consecuente'")
            elif not isinstance(regla['consecuente'], str):
                errores.append(f"Regla {id_regla}: 'consecuente' debe ser string")
            elif regla['consecuente'] not in self.catalogo:
                errores.append(
                    f"Regla {id_regla}: consecuente '{regla['consecuente']}' "
                    f"no en catálogo"
                )
        
        return errores
    
    def _detectar_ciclos(self) -> List[str]:
        """Detecta ciclos en la KB usando DFS."""
        errores = []
        
        # Construir grafo de dependencias
        self.grafo = {}
        for regla in self.reglas:
            cons = regla.get('consecuente')
            if cons not in self.grafo:
                self.grafo[cons] = set()
            for ant in regla.get('antecedentes', []):
                self.grafo[cons].add(ant)
        
        # Detectar ciclos con DFS
        visitados = set()
        rec_stack = set()
        
        def dfs(nodo: str, camino: List[str]) -> None:
            """DFS recursivo para detectar ciclos."""
            visitados.add(nodo)
            rec_stack.add(nodo)
            
            if nodo in self.grafo:
                for vecino in self.grafo[nodo]:
                    if vecino not in visitados:
                        dfs(vecino, camino + [nodo])
                    elif vecino in rec_stack:
                        # Ciclo encontrado
                        ciclo = camino + [nodo, vecino]
                        errores.append(f"CICLO DETECTADO: {' → '.join(ciclo)}")
            
            rec_stack.remove(nodo)
        
        # Ejecutar DFS desde cada nodo no visitado
        for nodo in self.grafo:
            if nodo not in visitados:
                dfs(nodo, [])
        
        return errores
    
    def _validar_diagnosticos(self) -> List[str]:
        """Verifica que todos los diagnósticos sean alcanzables."""
        errores = []
        
        for diag in self.diagnosticos:
            if diag not in self.catalogo:
                errores.append(
                    f"Diagnóstico '{diag}' no existe en catálogo_hechos"
                )
            
            # Verificar que es consecuente de al menos una regla
            es_consecuente = any(
                r.get('consecuente') == diag for r in self.reglas
            )
            if not es_consecuente:
                errores.append(
                    f"Diagnóstico '{diag}' nunca es consecuente de regla"
                )
        
        return errores


class CargadorKB:
    """Carga la KB con validaciones previas."""
    
    @staticmethod
    def cargar(ruta_kb: str) -> Tuple[bool, Dict, List[str]]:
        """
        Carga y valida la KB.
        
        Args:
            ruta_kb: Ruta al archivo JSON
            
        Returns:
            (exito, kb_dict, lista_errores)
        """
        validador = ValidadorKB(ruta_kb)
        es_valida, errores = validador.cargar_y_validar()
        
        return es_valida, validador.kb or {}, errores


def main() -> None:
    """Función de prueba del validador."""
    print("="*70)
    print("VALIDADOR DE BASE DE CONOCIMIENTO")
    print("="*70)
    
    validador = ValidadorKB("base_conocimiento.json")
    es_valida, errores = validador.cargar_y_validar()
    
    if es_valida:
        print("\n✅ Base de Conocimiento VÁLIDA")
        print(f"   • Reglas: {len(validador.reglas)}")
        print(f"   • Hechos en catálogo: {len(validador.catalogo)}")
        print(f"   • Diagnósticos: {len(validador.diagnosticos)}")
    else:
        print("\n❌ Base de Conocimiento INVÁLIDA")
        print("\nErrores encontrados:")
        for i, error in enumerate(errores, 1):
            print(f"   {i}. {error}")


if __name__ == "__main__":
    main()
    """Valida la integridad de la Base de Conocimiento."""
    
    def __init__(self, ruta_kb: str):
        """
        Inicializa el validador.
        
        Args:
            ruta_kb: Ruta al archivo JSON
        """
        self.ruta_kb = ruta_kb
        self.kb = None
        self.reglas = []
        self.catalogo = set()
        self.diagnosticos = set()
        
    def cargar_y_validar(self) -> Tuple[bool, List[str]]:
        """
        Carga y valida completamente la KB.
        
        Returns:
            (es_valida, lista_errores)
        """
        errores = []
        
        # 1. Cargar JSON
        try:
            with open(self.ruta_kb, 'r', encoding='utf-8') as f:
                self.kb = json.load(f)
        except FileNotFoundError:
            return False, [f"Archivo no encontrado: {self.ruta_kb}"]
        except json.JSONDecodeError as e:
            return False, [f"JSON inválido: {e}"]
        
        # 2. Validar estructura básica
        errores.extend(self._validar_estructura())
        if errores:
            return False, errores
        
        # 3. Extraer catálogos
        self.catalogo = set(self.kb.get('catalogo_hechos', []))
        self.diagnosticos = set(self.kb.get('diagnosticos', []))
        self.reglas = self.kb.get('reglas', [])
        
        # 4. Validar reglas
        errores.extend(self._validar_reglas())
        
        # 5. Detectar ciclos
        errores.extend(self._detectar_ciclos())
        
        # 6. Validar diagnósticos
        errores.extend(self._validar_diagnosticos())
        
        return len(errores) == 0, errores
    
    def _validar_estructura(self) -> List[str]:
        """Valida la estructura general del JSON."""
        errores = []
        
        if not isinstance(self.kb, dict):
            errores.append("KB debe ser un objeto JSON")
            return errores
        
        if 'reglas' not in self.kb:
            errores.append("Falta clave 'reglas' en KB")
        
        if not isinstance(self.kb.get('reglas'), list):
            errores.append("'reglas' debe ser una lista")
        
        return errores
    
    def _validar_reglas(self) -> List[str]:
        """Valida cada regla individualmente."""
        errores = []
        
        for regla in self.reglas:
            id_regla = regla.get('id', 'DESCONOCIDA')
            
            # Verificar estructura de regla
            if not isinstance(regla, dict):
                errores.append(f"Regla {id_regla} no es objeto")
                continue
            
            if 'antecedentes' not in regla:
                errores.append(f"Regla {id_regla}: falta 'antecedentes'")
            elif not isinstance(regla['antecedentes'], list):
                errores.append(f"Regla {id_regla}: 'antecedentes' debe ser lista")
            else:
                # Verificar que antecedentes existen en catálogo
                for ant in regla['antecedentes']:
                    if ant not in self.catalogo:
                        errores.append(
                            f"Regla {id_regla}: antecedente '{ant}' no en catálogo"
                        )
            
            if 'consecuente' not in regla:
                errores.append(f"Regla {id_regla}: falta 'consecuente'")
            elif not isinstance(regla['consecuente'], str):
                errores.append(f"Regla {id_regla}: 'consecuente' debe ser string")
            elif regla['consecuente'] not in self.catalogo:
                errores.append(
                    f"Regla {id_regla}: consecuente '{regla['consecuente']}' "
                    f"no en catálogo"
                )
        
        return errores
    
    def _detectar_ciclos(self) -> List[str]:
        """Detecta ciclos en la KB usando DFS."""
        errores = []
        
        # Construir grafo de dependencias
        G = nx.DiGraph()
        
        for regla in self.reglas:
            cons = regla.get('consecuente')
            for ant in regla.get('antecedentes', []):
                G.add_edge(ant, cons)
        
        # Detectar ciclos
        try:
            ciclos = list(nx.simple_cycles(G))
            for ciclo in ciclos:
                errores.append(f"CICLO DETECTADO: {' → '.join(ciclo)}")
        except:
            pass
        
        return errores
    
    def _validar_diagnosticos(self) -> List[str]:
        """Verifica que todos los diagnósticos sean alcanzables."""
        errores = []
        
        for diag in self.diagnosticos:
            if diag not in self.catalogo:
                errores.append(
                    f"Diagnóstico '{diag}' no existe en catálogo_hechos"
                )
            
            # Verificar que es consecuente de al menos una regla
            es_consecuente = any(
                r.get('consecuente') == diag for r in self.reglas
            )
            if not es_consecuente:
                errores.append(
                    f"Diagnóstico '{diag}' nunca es consecuente de regla"
                )
        
        return errores


class CargadorKB:
    """Carga la KB con validaciones previas."""
    
    @staticmethod
    def cargar(ruta_kb: str) -> Tuple[bool, Dict, List[str]]:
        """
        Carga y valida la KB.
        
        Args:
            ruta_kb: Ruta al archivo JSON
            
        Returns:
            (exito, kb_dict, lista_errores)
        """
        validador = ValidadorKB(ruta_kb)
        es_valida, errores = validador.cargar_y_validar()
        
        return es_valida, validador.kb or {}, errores


def main() -> None:
    """Función de prueba del validador."""
    print("="*70)
    print("VALIDADOR DE BASE DE CONOCIMIENTO")
    print("="*70)
    
    validador = ValidadorKB("base_conocimiento.json")
    es_valida, errores = validador.cargar_y_validar()
    
    if es_valida:
        print("\n✅ Base de Conocimiento VÁLIDA")
        print(f"   • Reglas: {len(validador.reglas)}")
        print(f"   • Hechos en catálogo: {len(validador.catalogo)}")
        print(f"   • Diagnósticos: {len(validador.diagnosticos)}")
    else:
        print("\n❌ Base de Conocimiento INVÁLIDA")
        print("\nErrores encontrados:")
        for i, error in enumerate(errores, 1):
            print(f"   {i}. {error}")


if __name__ == "__main__":
    main()
