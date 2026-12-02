# Mis Lupins

Sitio de la comunidad de lectores de la revista Lúpin para catalogar números, buscar planitos e historietas, seguir colecciones y encontrar canjes.

## Catálogo

**Lúpin**:
La revista de historietas y planitos publicada entre 1966 y 2007.
_Avoid_: Revista (cuando se refiere a un número), publicación.

**Número**:
Una edición publicada de Lúpin, identificada por su número (1..499).
_Avoid_: Ejemplar, revista, issue.

**Copia**:
Un objeto físico de un número que posee un coleccionista.
_Avoid_: Ejemplar (en el dominio nuevo).

**Tapa**:
La imagen de portada de un número.
_Avoid_: Cover.

**Catálogo**:
El conjunto completo de números de Lúpin, del 1 al 499.
_Avoid_: Listado, inventario.

**Personaje**:
Un personaje que aparece en las historietas.
_Avoid_: Character.

**Historieta**:
Una historia publicada en un número, asociada a un personaje.
_Avoid_: Cómic.

**Planito**:
Un plano, esquema o nota publicada en un número.
_Avoid_: Esquema, tutorial.

## Colección

**Coleccionista**:
Una persona registrada que tiene una colección de números.
_Avoid_: Usuario, cuenta.

**Lupinauta**:
Nombre afectivo de la comunidad para un coleccionista. No es un rol ni una entidad del modelo.
_Avoid_: Usarlo como sinónimo técnico de coleccionista.

**Colección**:
El conjunto de tenencias de un coleccionista.
_Avoid_: Collection, inventario.

**Tenencia**:
La relación entre un coleccionista y un número que tiene.
_Avoid_: Item, ejemplar, ownership.

**Existente**:
Estado de una tenencia cuando el coleccionista tiene al menos una copia del número.
_Avoid_: Owned, disponible.

**Repetida**:
Estado de una tenencia cuando el coleccionista tiene dos o más copias del número y al menos una disponible para canje. El sistema no guarda la cantidad de copias.
_Avoid_: Duplicada, extra.

**Faltante**:
Número que el coleccionista no tiene.
_Avoid_: Missing, ausente.

**Búsqueda**:
La intención de un coleccionista de conseguir un número. En esta versión se deriva de que el número falta en su colección.
_Avoid_: Wishlist, lista de deseos.

## Intercambio

**Canje**:
El intercambio de copias entre dos coleccionistas. El sistema muestra coincidencias y un canal de contacto; no gestiona la transacción.
_Avoid_: Trade, intercambio.

**Coincidencia**:
Par de coleccionistas donde uno tiene repetido un número que al otro le falta.
_Avoid_: Match, oportunidad.
