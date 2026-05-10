# Sistema Experto de Diagnostico Medico

Proyecto de Inteligencia Artificial Simbolica basado en logica proposicional, clausulas de Horn y encadenamiento hacia adelante.

## Resumen

El sistema implementa un motor de inferencia de proposito general que determina si un objetivo `alpha` es consecuencia logica de una base de conocimiento `KB` y de un conjunto inicial de hechos `delta`.

La solucion se especializa en un dominio medico, pero el motor funciona con cualquier KB que siga la misma estructura JSON.

## Estructura del proyecto

```text
base_conocimiento.json   Base de conocimiento externa
proyecto_inferencia.py   Motor de inferencia forward chaining
kb_loader.py             Carga y validacion logica/estructural de la KB
ui.py                    Interfaz de consola
test_engine.py           Casos de prueba
main.py                  Menu principal
prueba_final.py          Ejecucion integral de ejemplo
```

## Requisitos del enunciado y estado

- KB externa en JSON: cumplido.
- Minimo 50 reglas: cumplido con 56 reglas.
- Interdependencia entre reglas y hechos intermedios: cumplido.
- Restriccion de Horn: cumplido.
- Aciclicidad: validada en `kb_loader.py`.
- Alcanzabilidad y ausencia de islas: validada en `kb_loader.py`.
- Motor con forward chaining y punto fijo: cumplido.
- Traza de explicacion: cumplido.
- Pruebas de funcionamiento: cumplido.

## Estadisticas actuales de la KB

- Reglas: 56
- Hechos unicos en catalogo: 126
- Diagnosticos finales: 32

## Formato de la KB

```json
{
  "reglas": [
    {
      "id": "R1",
      "antecedentes": ["Hecho_A", "Hecho_B"],
      "consecuente": "Hecho_C"
    }
  ],
  "catalogo_hechos": ["Hecho_A", "Hecho_B", "Hecho_C"],
  "diagnosticos": ["Hecho_C"]
}
```

## Algoritmo implementado

`MotorInferencia.ejecutar_inferencia()` sigue el flujo pedido por el proyecto:

1. Carga los hechos iniciales en una memoria de trabajo.
2. Recorre las reglas hasta alcanzar el punto fijo.
3. Si una regla puede activarse y su consecuente es nuevo, lo agrega a memoria.
4. Registra cada activacion en la traza.
5. Si el objetivo aparece, termina con exito.
6. Si una iteracion completa no produce hechos nuevos, termina sin exito.

La salida tiene esta forma:

```python
{
    "encontrado": bool,
    "traza": list,
    "memoria_final": set,
    "pasos_inferencia": int,
    "reglas_activadas": int
}
```

## Validaciones de la KB

El validador comprueba:

- estructura JSON obligatoria;
- duplicados en catalogo y diagnosticos;
- ids de reglas duplicados;
- reglas Horn bien formadas;
- antecedentes y consecuentes presentes en el catalogo;
- ausencia de ciclos;
- diagnosticos definidos como consecuentes;
- alcanzabilidad completa desde hechos base.

## Ejecucion

### Menu principal

```bash
python3 main.py
```

### Validar la base de conocimiento

```bash
python3 kb_loader.py
```

### Ejecutar las pruebas

```bash
python3 test_engine.py
```

### Ejecutar un caso integral

```bash
python3 prueba_final.py
```

## Casos de prueba incluidos

- Neumonia
- Gripe
- Diabetes tipo 1
- Objetivo inexistente
- Sintomas insuficientes

## Observaciones

- El motor, la KB, el validador y las pruebas usan solo la libreria estandar de Python.
- La KB fue limpiada para eliminar duplicados en el catalogo.
- El codigo fue alineado con el enunciado para que la validacion academica sea defendible.
