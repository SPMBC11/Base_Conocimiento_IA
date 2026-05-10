import json

# ==========================================================
# PARTE 1: ESTRUCTURA DE DATOS (NO MODIFICAR)
# ==========================================================
class Regla:
    def __init__(self, id_regla, antecedentes, consecuente):
        self.id_regla = id_regla
        self.antecedentes = set(antecedentes)  
        self.consecuente = consecuente

    def __str__(self):
        antecedentes = " AND ".join(sorted(self.antecedentes))
        return f"{self.id_regla}: {antecedentes} -> {self.consecuente}"

class MotorInferencia:
    def __init__(self, ruta_kb):
        self.reglas = self.cargar_kb(ruta_kb)
        self.memoria_trabajo = set()

    def cargar_kb(self, ruta):
        """Carga las reglas desde un archivo JSON."""
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            return [Regla(r.get('id'), r['antecedentes'], r['consecuente']) for r in datos['reglas']]
        except Exception as e:
            print(f"Error al cargar la Base de Conocimiento: {e}")
            return []

    # ==========================================================
    # PARTE 2: ALGORITMO DE ENCADENAMIENTO HACIA ADELANTE
    # ==========================================================
    def ejecutar_inferencia(self, hechos_iniciales: list, objetivo: str) -> dict:
        """
        Implementa Forward Chaining (Encadenamiento Hacia Adelante).
        
        Entradas:
        - hechos_iniciales: Lista de síntomas iniciales (ej. ["Fiebre", "Tos"])
        - objetivo: El diagnóstico a verificar (ej. "Neumonia")
        
        Retorna:
        - Diccionario con:
            * "encontrado": bool (True si es consecuencia lógica)
            * "traza": lista de reglas activadas
            * "memoria_final": conjunto de todos los hechos derivados
            * "pasos_inferencia": número de iteraciones
            * "reglas_activadas": número total de reglas usadas
        """
        self.memoria_trabajo = set(hechos_iniciales)
        traza = []
        pasos_inferencia = 0

        if objetivo in self.memoria_trabajo:
            return {
                "encontrado": True,
                "traza": traza,
                "memoria_final": set(self.memoria_trabajo),
                "pasos_inferencia": pasos_inferencia,
                "reglas_activadas": 0
            }
        
        # CICLO DE PUNTO FIJO
        hubo_cambios = True
        while hubo_cambios:
            pasos_inferencia += 1
            hubo_cambios = False
            
            for regla in self.reglas:
                # Verificar si los antecedentes son subconjunto de memoria_trabajo
                if regla.antecedentes.issubset(self.memoria_trabajo):
                    # Si el consecuente es nuevo
                    if regla.consecuente not in self.memoria_trabajo:
                        # Agregar a memoria de trabajo
                        self.memoria_trabajo.add(regla.consecuente)
                        traza.append(regla)
                        hubo_cambios = True
                        
                        # Verificar si encontramos el objetivo
                        if regla.consecuente == objetivo:
                            return {
                                "encontrado": True,
                                "traza": traza,
                                "memoria_final": set(self.memoria_trabajo),
                                "pasos_inferencia": pasos_inferencia,
                                "reglas_activadas": len(traza)
                            }
        
        # Si se alcanza el punto fijo sin encontrar el objetivo
        return {
            "encontrado": False,
            "traza": traza,
            "memoria_final": set(self.memoria_trabajo),
            "pasos_inferencia": pasos_inferencia,
            "reglas_activadas": len(traza)
        }

# ==========================================================
# PARTE 3: EJECUCIÓN (PUEDEN MODIFICAR PARA PRUEBAS)
# ==========================================================
if __name__ == "__main__":
    # 1. Inicializar el motor con el archivo de reglas
    motor = MotorInferencia("base_conocimiento.json")

    # 2. Definir caso clínico de prueba
    sintomas = ["Fiebre", "Tos", "Dificultad_Respiratoria"]
    hipotesis = "Neumonia"

    print(f"--- Sistema Experto de Diagnóstico ---")
    print(f"Síntomas iniciales: {sintomas}")
    print(f"Objetivo a verificar: {hipotesis}")
    print("=" * 60)

    # 3. Ejecutar Inferencia
    resultado = motor.ejecutar_inferencia(sintomas, hipotesis)

    # 4. Mostrar resultado
    print(f"\n¿Es consecuencia lógica?: {resultado['encontrado']}")
    print(f"Reglas activadas: {resultado['reglas_activadas']}")
    print(f"Pasos de inferencia: {resultado['pasos_inferencia']}")
    print(f"\nTraza de Ejecución:")
    for i, regla in enumerate(resultado['traza'], 1):
        print(f"  Paso {i}: {regla}")
    print(f"\nMemoria de trabajo final ({len(resultado['memoria_final'])} hechos):")
    print(f"  {sorted(resultado['memoria_final'])}")
