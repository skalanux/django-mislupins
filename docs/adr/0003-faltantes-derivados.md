# Los faltantes se derivan

El PHP completaba un array de 499 posiciones en cada lectura y guardaba solo los estados 2 y 3.

Decidimos guardar únicamente filas para números que el coleccionista tiene (`owned` o `duplicated`). Faltante = no hay fila.

Hay menos datos y menos escrituras, las estadísticas salen con `COUNT` y el toggle puede crear, cambiar o borrar una fila. No se pueden representar “faltantes con detalle” sin una tabla aparte; si hace falta, se agrega una wishlist.
