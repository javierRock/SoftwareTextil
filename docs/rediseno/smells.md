# Smells del monolito modular — Práctica 8

La prioridad indica el impacto del acoplamiento o del cambio. Los hallazgos se
contrastan con la [matriz de refactorización](../refactoring/matriz.md) y los
[resultados de SonarQube](../refactoring/sonarqube-local.md).

| Categoría | Descripción | Módulo | Responsable | Prioridad | Estrategia de rediseño |
|---|---|---|---|---|---|
| DDD / DIP | La composición de Inventario dependía directamente de repositorios concretos de Catálogo. | Inventario | Alejandro | Alta | Aplicado: `config/inventario.py` construye los adaptadores. `ServicioInventario` solo recibe puertos de Catálogo. |
| SOLID / SRP | `ServicioReporteInventario` agrega datos y escribe PDF y XLSX. | Inventario | Alejandro | Media | Extraer exportadores por formato sin cambiar el contrato ni el contenido de los archivos. |
| DDD / Clean | Los adaptadores de Pedidos y Despachos construyen repositorios concretos de Inventario. | Pedidos / Despachos | Angelo / Fernando | Alta | Publicar operaciones de reserva y liberación en la API interna de Inventario; inyectarlas en ventas. |
| DDD / Clean | El cálculo de precios del Carrito depende de datos persistidos por Catálogo. | Carrito | Angelo | Media | Mantener el puerto de precio vigente e implementar su adaptador sobre una consulta pública de Catálogo. |
| DDD / SRP | Confirmar un despacho coordina guía, pedido, movimientos y saldo reservado. | Despachos | Fernando | Alta | Definir una operación de consumo de reservas en Inventario; conservar una transacción común y el orden de bloqueos por variante. |
| DDD | Las FK de Inventario y Ventas referencian variantes de Catálogo, y la lectura de Catálogo agrega stock. | Catálogo / Inventario / Ventas | Lizzy / Alejandro / Angelo | Media | Mantener la integridad de la BD mientras sea un monolito y concentrar las lecturas cruzadas en consultas públicas por ID. |
| SOLID / SRP | `PrendaViewSet` combina filtros de aplicación con filtros ORM para variantes visibles y administración. | Catálogo | Lizzy | Media | Unificar la construcción de la consulta de visibilidad en un adaptador de lectura, conservando los permisos. |
| Clean / DIP | Los módulos importaban permisos del adaptador HTTP de Usuarios. | Usuarios | Carlos | Media | Aplicado: los permisos por rol viven en `compartido.presentation`; la autenticación concreta sigue en Usuarios. |
| Clean / Seguridad | Los tokens opacos requieren acceso a la tabla de sesiones. | Usuarios | Carlos | Media | El login emite JWT y admite el token anterior. Se conserva el registro de sesión para poder revocar de inmediato ambos tipos de token. |
| Clean | `sembrar_demo` de Usuarios usa modelos de Catálogo e Inventario. | Usuarios | Carlos | Baja | Mover la preparación transversal a un comando de composición con operaciones públicas de cada módulo. |
| DDD / Clean | Pagos coordina su persistencia con el estado de Pedidos. | Pagos | Javier | Alta | Mantener `RepositorioPedidoPago` como puerto público y conservar la aprobación y el cambio de estado en una transacción. |
| SOLID / Clean | La selección de lectura con o sin bloqueo dentro de `ServicioPagos` depende de booleanos en helpers internos. | Pagos | Javier | Media | Hacer explícita la operación que recibe cada caso de uso para que no se pueda cambiar el bloqueo accidentalmente. |
