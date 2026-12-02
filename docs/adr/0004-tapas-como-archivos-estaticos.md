# Tapas como archivos estáticos

Hay 421 tapas GIF numeradas y un placeholder `sintapa.gif` que pesan ~60 MB. 419 tapas coinciden con filas del catálogo legacy; los números 220 y 245 tienen tapa aunque falten del catálogo; 78 números no tienen tapa (100, 136, 150 y 425–499).

Decidimos servirlas como archivos estáticos desde `static/covers/`, con `Issue.cover_filename` como nombre de archivo. No se suben por el admin en esta etapa.

Es simple y cacheable; el repositorio no incluye las 421 tapas, se copian en la migración con `import_legacy --covers-source`. Los 78 números sin tapa usan `sintapa.gif` como fallback. Si el volumen crece, se puede migrar a object storage sin cambiar el modelo.
