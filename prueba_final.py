# filename: prueba_final.py
"""Prueba integral del sistema"""

from proyecto_inferencia import MotorInferencia

motor = MotorInferencia('base_conocimiento.json')

# Caso complejo: Meningitis Bacteriana
print('='*70)
print('PRUEBA INTEGRAL: DIAGNÓSTICO DE MENINGITIS BACTERIANA')
print('='*70)

sintomas = ['Fiebre', 'Rigidez_Cuello', 'Petequias']
objetivo = 'Meningitis_Bacteriana'

print(f'\nSintomas iniciales: {sintomas}')
print(f'Objetivo: {objetivo}')

resultado = motor.ejecutar_inferencia(sintomas, objetivo)

print(f'\nResultado: {"POSITIVO" if resultado["encontrado"] else "NEGATIVO"}')
print(f'Reglas activadas: {resultado["reglas_activadas"]}')
print(f'Pasos: {resultado["pasos_inferencia"]}')

print(f'\nTraza:')
for i, regla in enumerate(resultado['traza'], 1):
    ants = ', '.join(sorted(regla.antecedentes))
    print(f'  {i}. {regla.id_regla}: {ants} -> {regla.consecuente}')

print(f'\nMemoria final: {sorted(resultado["memoria_final"])}')
