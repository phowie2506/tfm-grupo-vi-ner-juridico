# Extracción de Entidades Jurídicas en el Lenguaje Legal Colombiano

**Reconocimiento de Entidades Nombradas (NER) sobre sentencias del Consejo de Estado de Colombia**

Trabajo Fin de Máster · Grupo VI · Máster Universitario en Inteligencia Artificial
Universidad Internacional de La Rioja (UNIR)

Autores: Ronnie Rivera Valencia · Milton Rosas Tique
Director: Mikel Fernández Allende

---

## Descripción

Este repositorio contiene el corpus anotado, los notebooks de experimentación y el código del TFM del Grupo VI, cuyo objetivo es construir y evaluar un sistema de reconocimiento de entidades nombradas (NER) para el lenguaje jurídico colombiano.

El trabajo aporta dos contribuciones:

1. **Un corpus anotado** de 198 sentencias del Consejo de Estado de Colombia etiquetado manualmente con siete clases de entidad jurídica: `PARTE`, `FECHA_SENTENCIA`, `MEDIO_CONTROL`, `LEY`, `JUEZ`, `JUZGADO` y `RADICADO`. La calidad de la anotación se validó con un Kappa de Cohen de κ = 0.8779 (esquema BIO) y un F1 de tramo de 0.8322.

2. **Una comparativa empírica** de tres configuraciones de modelos NER en español evaluadas sobre el mismo conjunto de prueba: spaCy sin fine-tuning (baseline), spaCy con fine-tuning y RoBERTa-bne con fine-tuning.

## Resultados principales

| Modelo | F1 macro |
|---|---|
| spaCy baseline (sin fine-tuning) | 0.003 |
| **spaCy fine-tuned** | **0.789** |
| RoBERTa-bne fine-tuned | 0.144 |

> **Nota metodológica sobre RoBERTa-bne.** El bajo rendimiento de RoBERTa-bne se debe principalmente a una limitación de implementación: los documentos, con una media de ~7.985 tokens, se truncaron a la longitud máxima de 512 tokens que admite la arquitectura, por lo que el modelo solo procesó una fracción de cada documento. La comparación, por tanto, no se realizó en condiciones plenamente equitativas entre arquitecturas. El tratamiento de documentos largos mediante ventanas deslizantes (sliding-window) se identifica como la principal línea de trabajo futuro. El análisis completo se encuentra en la memoria del TFM.

## Estructura del repositorio

```
.
├── corpus/
│   └── corpus_ner_juridico_anonimizado.conll   # Corpus anotado (CoNLL, 4 columnas), anonimizado
├── notebooks/
│   ├── TFM_GrupoVI_NER_Experimentos.ipynb       # Experimentos completos (ejecutado)
│   └── IAA_Kappa_Cohen_NER_Juridico_Colombiano.ipynb  # Cálculo del acuerdo inter-anotador
├── anonimizar_corpus.py     # Script de anonimización de la clase PARTE
├── requirements.txt         # Versiones fijadas de las dependencias
├── LICENSE                  # Licencia MIT (código)
├── LICENSE-CORPUS           # Licencia CC BY 4.0 (corpus)
└── README.md
```

## Formato del corpus

El corpus está en formato **CoNLL de 4 columnas** (exportación de Label Studio):

```
token -X- _ etiqueta
```

donde la última columna contiene la etiqueta en esquema BIO (`B-`, `I-`, `O`). Las sentencias se separan por líneas en blanco y por el marcador `-DOCSTART-`.

Clases de entidad: `PARTE`, `FECHA_SENTENCIA`, `MEDIO_CONTROL`, `LEY`, `JUEZ`, `JUZGADO`, `RADICADO`.

## Entorno y dependencias

Los experimentos se ejecutaron en **Google Colaboratory** (Python 3.10) con GPU NVIDIA T4.

Versiones principales (ver `requirements.txt` para la lista completa):

- spaCy 3.7.4 (modelo `es_core_news_lg` v3.7.0)
- Transformers 4.44.0 · Datasets 2.19.0 · seqeval 1.2.2
- NumPy 1.26.4 · pandas 2.2.2 · scikit-learn
- matplotlib 3.9.0 · seaborn 0.13.2

## Reproducción de los experimentos

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/phowie2506/tfm-grupo-vi-ner-juridico.git
   ```
2. Abrir `notebooks/TFM_GrupoVI_NER_Experimentos.ipynb` en Google Colab (runtime con GPU T4).
3. Ejecutar las celdas en orden. El notebook instala automáticamente las dependencias en las versiones especificadas.

La partición del corpus es fija (`random_state=42`), por lo que los resultados son deterministas y reproducibles.

Para reproducir únicamente el acuerdo inter-anotador, ejecutar `notebooks/IAA_Kappa_Cohen_NER_Juridico_Colombiano.ipynb`.

## Datos, anonimización y consideraciones legales

Las sentencias del Consejo de Estado son **documentos públicos** por mandato del artículo 74 de la Constitución Política de Colombia y del artículo 57 de la Ley 1437 de 2011 (CPACA); su uso en investigación académica no requiere autorización específica.

Para su publicación como recurso abierto, el corpus ha sido **anonimizado**: los nombres de las personas físicas que actúan como partes procesales (entidad `PARTE`) se han sustituido por seudónimos ficticios y consistentes, en aplicación de la Ley 1581 de 2012 de Protección de Datos Personales de Colombia. La anonimización cubre todas las entidades `PARTE` anotadas en el corpus. Los nombres de los magistrados (entidad `JUEZ`) se conservan, por tratarse de funcionarios en ejercicio de una función pública cuya identificación forma parte del carácter público de la providencia judicial.

El script `anonimizar_corpus.py` documenta el procedimiento aplicado.

## Licencias

- **Código y notebooks:** MIT (ver `LICENSE`).
- **Corpus anotado:** Creative Commons Attribution 4.0 International — CC BY 4.0 (ver `LICENSE-CORPUS`).

## Cita recomendada

> Rivera Valencia, R. & Rosas Tique, M. (2026). *Corpus NER Grupo VI: Entidades jurídicas en sentencias del Consejo de Estado de Colombia*. Universidad Internacional de La Rioja (UNIR). https://github.com/phowie2506/tfm-grupo-vi-ner-juridico

---

*Este repositorio forma parte de un Trabajo Fin de Máster evaluado por UNIR. El contenido se publica con fines académicos y de reproducibilidad.*
