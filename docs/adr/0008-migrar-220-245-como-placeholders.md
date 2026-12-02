# Migrar los números 220 y 245 como placeholders

El catálogo legacy tiene 497 filas en `ejemplares`; faltan los números 220 y 245. Sin embargo, hay 27 tenencias que los referencian (14 y 13) y ambas tapas existen.

Decidimos crear los números 220 y 245 como `Issue` placeholders, con su tapa, antes de importar las tenencias. Cuarentenar las 27 filas habría perdido datos reales de colección; crear los placeholders mantiene la integridad y permite completar el contenido editorial más adelante.
