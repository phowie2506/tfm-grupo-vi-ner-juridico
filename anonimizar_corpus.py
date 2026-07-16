#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
anonimizar_corpus.py
--------------------
Anonimiza la clase PARTE de un corpus NER en formato CoNLL, sustituyendo los
nombres reales de las partes procesales por seudónimos ficticios y consistentes.

- Conserva la estructura del corpus (número de tokens, etiquetas B-/I-PARTE).
- Un mismo nombre real recibe siempre el mismo seudónimo (consistencia).
- El resto de clases (LEY, JUEZ, JUZGADO, etc.) NO se tocan.

Uso:
    python anonimizar_corpus.py entrada.conll salida.conll

También puede procesar una carpeta de splits:
    python anonimizar_corpus.py --carpeta corpus/splits/
    (procesa train.conll, dev.conll, test.conll y crea versiones *_anon.conll)

Formato CoNLL esperado (2 columnas, separador TAB o espacio):
    token    O
    token    B-PARTE
    token    I-PARTE
    <línea vacía = fin de sentencia>
"""

import sys
import os
import random
import hashlib

# ---------------------------------------------------------------------------
# Bancos de nombres ficticios (nombres y apellidos comunes en Colombia).
# Se combinan para generar seudónimos con apariencia realista.
# ---------------------------------------------------------------------------
NOMBRES = [
    "Carlos", "Andrés", "Jorge", "Luis", "Miguel", "Diego", "Fernando", "Ricardo",
    "Javier", "Óscar", "Alberto", "Camilo", "Sergio", "Mauricio", "Julián",
    "María", "Ana", "Laura", "Claudia", "Patricia", "Sandra", "Diana", "Carolina",
    "Mónica", "Adriana", "Paula", "Natalia", "Gloria", "Beatriz", "Lucía",
]
APELLIDOS = [
    "Ramírez", "Gómez", "Rodríguez", "López", "Martínez", "García", "Hernández",
    "Torres", "Vargas", "Jiménez", "Moreno", "Rojas", "Castro", "Ortiz", "Suárez",
    "Guerrero", "Mendoza", "Ríos", "Cárdenas", "Peña", "Restrepo", "Quintero",
    "Salazar", "Valencia", "Cortés", "Delgado", "Muñoz", "Reyes", "Núñez", "Acosta",
]

# Diccionario global de reemplazos: nombre_real_normalizado -> seudónimo
_reemplazos = {}


def _seudonimo_para(nombre_real, n_tokens):
    """
    Devuelve un seudónimo consistente para un nombre real dado.
    n_tokens: número de tokens que ocupaba el nombre original (para respetar longitud).
    El mismo nombre real siempre produce el mismo seudónimo.
    """
    clave = nombre_real.lower().strip()
    if clave in _reemplazos:
        return _reemplazos[clave]

    # Semilla determinista a partir del nombre real -> mismo resultado siempre
    semilla = int(hashlib.md5(clave.encode("utf-8")).hexdigest(), 16)
    rng = random.Random(semilla)

    # Generar tantos tokens como tenía el original (1 nombre + resto apellidos, aprox.)
    piezas = []
    for i in range(max(1, n_tokens)):
        if i == 0:
            piezas.append(rng.choice(NOMBRES))
        else:
            piezas.append(rng.choice(APELLIDOS))
    seudo = piezas
    _reemplazos[clave] = seudo
    return seudo


def anonimizar_sentencia(tokens, labels):
    """
    Recibe listas paralelas de tokens y labels de UNA sentencia.
    Devuelve nuevas listas con los tramos PARTE sustituidos por seudónimos.
    """
    nuevos_tokens = []
    nuevos_labels = []

    i = 0
    n = len(tokens)
    while i < n:
        lbl = labels[i]
        if lbl.endswith("PARTE") and lbl.startswith("B-"):
            # Recolectar el tramo completo B-PARTE (+ I-PARTE...)
            span_tokens = [tokens[i]]
            span_labels = [labels[i]]
            j = i + 1
            while j < n and labels[j] == "I-PARTE":
                span_tokens.append(tokens[j])
                span_labels.append(labels[j])
                j += 1

            nombre_real = " ".join(span_tokens)
            seudo_tokens = _seudonimo_para(nombre_real, len(span_tokens))

            # Reasignar etiquetas B-/I- al nuevo tramo
            for k, stok in enumerate(seudo_tokens):
                nuevos_tokens.append(stok)
                nuevos_labels.append("B-PARTE" if k == 0 else "I-PARTE")

            i = j  # saltar el tramo original completo
        else:
            nuevos_tokens.append(tokens[i])
            nuevos_labels.append(labels[i])
            i += 1

    return nuevos_tokens, nuevos_labels


def procesar_archivo(ruta_entrada, ruta_salida):
    """Lee un CoNLL, anonimiza PARTE y escribe el resultado."""
    with open(ruta_entrada, "r", encoding="utf-8") as f:
        lineas = f.readlines()

    salida = []
    tokens, labels = [], []
    sep = "\t"  # separador de salida

    def volcar_sentencia():
        if tokens:
            nt, nl = anonimizar_sentencia(tokens, labels)
            for tok, lbl in zip(nt, nl):
                salida.append(f"{tok}{sep}{lbl}")
            salida.append("")  # línea vacía separadora

    for linea in lineas:
        linea = linea.rstrip("\n")
        if linea.strip() == "":
            volcar_sentencia()
            tokens, labels = [], []
        elif linea.startswith("#"):
            salida.append(linea)  # conservar comentarios
        else:
            partes = linea.split()
            if len(partes) >= 2:
                tokens.append(partes[0])
                labels.append(partes[-1])
    volcar_sentencia()  # última sentencia si el archivo no acaba en línea vacía

    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write("\n".join(salida).rstrip("\n") + "\n")

    print(f"  ✅ {ruta_entrada}  ->  {ruta_salida}")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)

    if args[0] == "--carpeta":
        carpeta = args[1]
        for nombre in ["train.conll", "dev.conll", "test.conll"]:
            ent = os.path.join(carpeta, nombre)
            if os.path.exists(ent):
                sal = os.path.join(carpeta, nombre.replace(".conll", "_anon.conll"))
                procesar_archivo(ent, sal)
            else:
                print(f"  ⚠️  No encontrado: {ent}")
    else:
        entrada = args[0]
        salida = args[1] if len(args) > 1 else entrada.replace(".conll", "_anon.conll")
        procesar_archivo(entrada, salida)

    # Reporte de cuántas partes distintas se anonimizaron
    print(f"\n  Total de nombres de PARTE distintos anonimizados: {len(_reemplazos)}")
    print("  (Guarda este script; NO subas el mapa de reemplazos al repositorio.)")


if __name__ == "__main__":
    main()
