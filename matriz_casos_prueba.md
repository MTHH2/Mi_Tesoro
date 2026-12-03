# Matriz de casos de prueba - Mi Tesoro

| ID   | Requisito                       | Entrada                             | Resultado esperado                 | Prueba automática                                 |
| ---- | ------------------------------- | ----------------------------------- | ---------------------------------- | ------------------------------------------------- |
| CP01 | Registrar usuario               | Usuario y contraseña válidos        | Crear usuario correctamente        | test_registrar_usuario                            |
| CP02 | Asignar grupo                   | Usuario recién registrado           | Asignar grupo Cliente              | test_asignar_grupo_cliente                        |
| CP03 | Evitar usuarios duplicados      | Nombre de usuario existente         | Impedir el registro duplicado      | test_impedir_usuario_duplicado                    |
| CP04 | Iniciar sesión                  | Credenciales correctas              | Iniciar sesión correctamente       | test_iniciar_sesion_correctamente                 |
| CP05 | Validar credenciales            | Contraseña incorrecta               | Rechazar el inicio de sesión       | test_rechazar_credenciales_incorrectas            |
| CP06 | Proteger panel administrativo   | Usuario administrador autenticado   | Permitir el acceso                 | test_acceso_panel_administrador                   |
| CP07 | Restringir panel administrativo | Usuario cliente autenticado         | Impedir el acceso                  | test_impedir_acceso_cliente_a_panel_administrador |
| CP08 | Proteger páginas privadas       | Usuario sin sesión                  | Redirigir al inicio de sesión      | test_impedir_acceso_sin_sesion                    |
| CP09 | Crear franja de agenda          | Fecha y horario válidos             | Guardar la franja                  | test_crear_franja_agenda                          |
| CP10 | Crear reserva                   | Franja disponible                   | Registrar la reserva               | test_crear_reserva                                |
| CP11 | Evitar reservas duplicadas      | Dos reservas para la misma franja   | Impedir la segunda reserva         | test_impedir_reservas_duplicadas                  |
| CP12 | Conservar historial             | Reserva cancelada                   | Mantener el registro de la reserva | test_conservar_historial_de_reservas              |
| CP13 | Validar dedicatoría             | Contenido vacío                     | Rechazar el registro               | test_rechazar_dedicatoria_sin_contenido           |
| CP14 | Validar disponibilidad          | Franja no disponible                | Impedir el registro                | test_rechazar_franja_no_disponible                |
| CP15 | Registrar dedicatoría           | Contenido y franja válidos          | Crear dedicatoría y ocupar franja  | test_registrar_dedicatoria_y_ocupar_franja        |
| CP16 | Cancelar dedicatoría            | Dedicatoría propia                  | Cancelar y liberar franja          | test_cancelar_dedicatoria_y_liberar_franja        |
| CP17 | Proteger información            | Intentar cancelar dedicatoría ajena | Impedir la operación               | test_impedir_cancelar_dedicatoria_de_otro_usuario |
| CP18 | Filtrar poemas                  | Poemas publicados y borradores      | Mostrar solamente publicados       | test_listar_solo_poemas_publicados                |
| CP19 | Registrar favoritos             | Usuario y poema                     | Registrar favorito                 | test_registrar_poema_favorito                     |
| CP20 | Proteger categorías             | Categoría con poemas asociados      | Impedir su eliminación             | test_proteger_categoria_con_poemas                |
