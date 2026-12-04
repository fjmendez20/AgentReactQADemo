# PLANTILLA DE PLAN DE PRUEBAS

**Instrucciones:** Completa cada seccion reemplazando el texto entre `[corchetes]`. Las secciones marcadas con *(ejemplo)* te muestran como llenarlo usando el caso de Login en LinkedIn.

---

## INFORMACION GENERAL DEL PROYECTO

| Campo | Valor |
|---|---|
| Proyecto | [Nombre del proyecto] |
| Feature/Modulo | [Nombre de la funcionalidad] |
| ID de Historia de Usuario | [ID de la HU, ej: HU-001] |
| Autor del Test Plan | [Tu nombre] |
| Fecha de creacion | [DD/MM/AAAA] |
| Version | [1.0] |
| Estado | [Borrador / En revision / Aprobado] |

---

## 1. HISTORIA DE USUARIO

**Como** [tipo de usuario]  
**Quiero** [accion que desea realizar]  
**Para** [beneficio o valor que obtiene]

*(Ejemplo: Como usuario registrado, Quiero iniciar sesion en LinkedIn, Para acceder a mi perfil profesional y aprovechar las funcionalidades de la red.)*

### Criterios de Aceptacion

| # | Criterio | Verificable |
|---|---|---|
| CA-01 | [Describe el criterio] | Si/No |
| CA-02 | [Describe el criterio] | Si/No |
| CA-03 | [Describe el criterio] | Si/No |
| CA-04 | [Describe el criterio] | Si/No |

*(Ejemplo:)*
| # | Criterio | Verificable |
|---|---|---|
| CA-01 | El usuario debe ingresar correo electronico y contrasena validos para iniciar sesion | Si |
| CA-02 | Al autenticarse correctamente, debe dirigirse a la pantalla principal | Si |
| CA-03 | Mostrar mensaje de error si las credenciales son incorrectas | Si |
| CA-04 | Bloquear temporalmente la cuenta tras varios intentos fallidos | Si |

---

## 2. OBJETIVO DEL PLAN DE PRUEBAS

[Describe el proposito del plan. Que se validara? Que riesgos se buscan mitigar?]

*(Ejemplo: Validar que el proceso de inicio de sesion funcione correctamente, garantizando el acceso seguro y confiable al perfil del usuario en LinkedIn.)*

---

## 3. ALCANCE

### Incluido en las pruebas

| # | Funcionalidad/Flujo |
|---|---|
| 1 | [Describe que SI se probara] |
| 2 | [Describe que SI se probara] |
| 3 | [Describe que SI se probara] |

### Excluido de las pruebas

| # | Funcionalidad/Flujo | Razon de exclusion |
|---|---|---|
| 1 | [Que NO se probara] | [Por que] |
| 2 | [Que NO se probara] | [Por que] |

*(Ejemplo:)*
- *Incluye: Flujo de login con credenciales validas e invalidas, manejo de errores y redireccion*
- *Excluye: Recuperacion de contrasena (fuera del sprint), Registro de nuevos usuarios (otra HU)*

---

## 4. ESTRATEGIA DE PRUEBAS

**Enfoque general:** [Manual / Automatizado / Mixto]

**Priorizacion:**
1. [Pruebas criticas primero - cuales?]
2. [Pruebas de riesgo medio - cuales?]
3. [Pruebas de bajo riesgo - cuales?]

**Criterios de entrada:**
- [Que debe estar listo antes de empezar a probar]
- [Ej: Build desplegado en ambiente de QA, datos de prueba disponibles]

**Criterios de salida:**
- [Cuando se considera que las pruebas estan completas]
- [Ej: 100% de casos criticos ejecutados, 0 bugs bloqueantes abiertos]

---

## 5. FUNCIONALIDADES A PROBAR

| # | Funcionalidad | Derivada de | Prioridad |
|---|---|---|---|
| F-01 | [Descripcion] | [CA-XX / Regla de negocio] | Alta/Media/Baja |
| F-02 | [Descripcion] | [CA-XX / Regla de negocio] | Alta/Media/Baja |
| F-03 | [Descripcion] | [CA-XX / Regla de negocio] | Alta/Media/Baja |
| F-04 | [Descripcion] | [CA-XX / Regla de negocio] | Alta/Media/Baja |
| F-05 | [Descripcion] | [CA-XX / Regla de negocio] | Alta/Media/Baja |

*(Ejemplo:)*
| # | Funcionalidad | Derivada de | Prioridad |
|---|---|---|---|
| F-01 | Login con usuario valido | CA-01, CA-02 | Alta |
| F-02 | Login con credenciales incorrectas | CA-03 | Alta |
| F-03 | Multiples intentos fallidos | CA-04 | Alta |
| F-04 | Redireccion post-login | CA-02 | Media |
| F-05 | Validacion de mensajes de error | CA-03 | Media |

---

## 6. TECNICAS DE PRUEBA (ISTQB)

| Tecnica | Aplicacion en este caso | Ejemplo concreto |
|---|---|---|
| Particion equivalente | [Donde aplica] | [Ejemplo] |
| Valores limite | [Donde aplica] | [Ejemplo] |
| Tabla/Prueba de decision | [Donde aplica] | [Ejemplo] |
| Transicion de estados | [Donde aplica] | [Ejemplo] |
| Exploratoria | [Donde aplica] | [Ejemplo] |

*(Ejemplo:)*
| Tecnica | Aplicacion | Ejemplo concreto |
|---|---|---|
| Particion equivalente | Campo de email | Email valido vs email invalido |
| Valores limite | Intentos fallidos | 2 intentos (bajo limite), 3 (limite), 4 (sobre limite) |
| Prueba de decision | Flujo post-login | Login correcto -> redirige a home page |
| Exploratoria | Formulario general | Probar inputs vacios, copy-paste entre campos |

---

## 7. TIPOS DE PRUEBA

| Tipo | Aplica? | Que se valida | Justificacion |
|---|---|---|---|
| Funcionales | Si/No | [Descripcion] | [Por que] |
| No funcionales | Si/No | [Descripcion] | [Por que] |
| GUI | Si/No | [Descripcion] | [Por que] |
| Usabilidad | Si/No | [Descripcion] | [Por que] |
| Seguridad | Si/No | [Descripcion] | [Por que] |
| Portabilidad | Si/No | [Descripcion] | [Por que] |
| Regresion | Si/No | [Descripcion] | [Por que] |

---

## 8. NIVELES DE PRUEBA

| Nivel | Aplica? | Que se valida | Responsable |
|---|---|---|---|
| Componente (Unitarias) | Si/No | [Descripcion] | [Dev / QA] |
| Integracion | Si/No | [Descripcion] | [Dev / QA] |
| Sistema | Si/No | [Descripcion] | [QA] |
| Aceptacion | Si/No | [Descripcion] | [QA + PO] |

*(Ejemplo:)*
| Nivel | Aplica? | Que se valida | Responsable |
|---|---|---|---|
| Componente | Si | Servicio de autenticacion aislado (login API) | Dev |
| Integracion | Si | Comunicacion frontend-backend del login | QA |
| Sistema | Si | Flujo completo: login hasta home de LinkedIn | QA |
| Aceptacion | Si | Flujo de login desde perspectiva del usuario final | QA + PO |

---

## 9. CASOS DE PRUEBA

### Caso CP-001
| Campo | Detalle |
|---|---|
| **ID** | CP-001 |
| **Titulo** | [Titulo descriptivo del caso] |
| **Precondiciones** | [Que debe existir antes de ejecutar] |
| **Prioridad** | Alta / Media / Baja |
| **Tipo** | Positivo / Negativo / Borde |

**Pasos:**

| Paso | Accion | Datos de prueba | Resultado esperado |
|---|---|---|---|
| 1 | [Accion] | [Datos] | [Resultado] |
| 2 | [Accion] | [Datos] | [Resultado] |
| 3 | [Accion] | [Datos] | [Resultado] |

---

### Caso CP-002
| Campo | Detalle |
|---|---|
| **ID** | CP-002 |
| **Titulo** | [Titulo descriptivo del caso] |
| **Precondiciones** | [Que debe existir antes de ejecutar] |
| **Prioridad** | Alta / Media / Baja |
| **Tipo** | Positivo / Negativo / Borde |

**Pasos:**

| Paso | Accion | Datos de prueba | Resultado esperado |
|---|---|---|---|
| 1 | [Accion] | [Datos] | [Resultado] |
| 2 | [Accion] | [Datos] | [Resultado] |
| 3 | [Accion] | [Datos] | [Resultado] |

---

*(Repite esta estructura para cada caso de prueba. Se recomienda un minimo de 8-10 casos.)*

---

## 10. ESTRATEGIA DE EJECUCION

### Automatizado vs. Manual

| Categoria | Casos | Justificacion |
|---|---|---|
| Automatizar | [Cuales] | [Por que] |
| Manual | [Cuales] | [Por que] |

### Orden de ejecucion

1. **Smoke tests:** [Cuales se ejecutan primero para validar estabilidad]
2. **Pruebas criticas:** [Casos de prioridad alta]
3. **Pruebas de regresion:** [Casos que validan que nada existente se rompio]
4. **Pruebas exploratorias:** [Sesiones de exploracion libre]

### CI/CD
[Describir integracion con pipeline si aplica, o indicar "No aplica"]

---

## 11. ANALISIS DE RIESGOS

| # | Riesgo | Impacto | Probabilidad | Mitigacion |
|---|---|---|---|---|
| R-01 | [Descripcion del riesgo] | Alto/Medio/Bajo | Alta/Media/Baja | [Accion de mitigacion] |
| R-02 | [Descripcion del riesgo] | Alto/Medio/Bajo | Alta/Media/Baja | [Accion de mitigacion] |
| R-03 | [Descripcion del riesgo] | Alto/Medio/Bajo | Alta/Media/Baja | [Accion de mitigacion] |
| R-04 | [Descripcion del riesgo] | Alto/Medio/Bajo | Alta/Media/Baja | [Accion de mitigacion] |

*(Ejemplo:)*
| # | Riesgo | Impacto | Probabilidad | Mitigacion |
|---|---|---|---|---|
| R-01 | Fallo en autenticacion valida | Alto | Media | Cobertura completa de casos positivos |
| R-02 | Redireccion incorrecta post-login | Medio | Baja | Pruebas de flujo end-to-end |
| R-03 | Mensajes ambiguos en errores | Medio | Alta | Validacion manual de textos |
| R-04 | No bloqueo tras intentos fallidos | Alto | Media | Pruebas de valores limite en intentos |

---

## 12. ENTORNOS DE PRUEBA

| Entorno | Proposito | URL/Acceso |
|---|---|---|
| Desarrollo | [Proposito] | [URL o indicaciones] |
| QA/Certificacion | [Proposito] | [URL o indicaciones] |
| Staging/Pre-prod | [Proposito] | [URL o indicaciones] |
| Produccion | [Proposito] | [URL o indicaciones] |

---

## 13. DISPOSITIVOS Y NAVEGADORES

| Plataforma | Dispositivo/Navegador | Version | Prioridad |
|---|---|---|---|
| Desktop | [Chrome / Firefox / Edge / Safari] | [Version] | Alta/Media/Baja |
| Mobile | [Android / iOS] | [Version] | Alta/Media/Baja |
| Tablet | [Si aplica] | [Version] | Alta/Media/Baja |

---

## 14. DATOS DE PRUEBA

| Tipo de dato | Valor | Uso |
|---|---|---|
| [Dato valido] | [Valor ejemplo] | [En que caso se usa] |
| [Dato invalido] | [Valor ejemplo] | [En que caso se usa] |
| [Dato de borde] | [Valor ejemplo] | [En que caso se usa] |

**Consideraciones de datos sensibles:** [Indicar si se usan datos anonimizados, como se manejan credenciales de prueba, etc.]

---

## 15. NOTAS Y RECOMENDACIONES

[Espacio para observaciones adicionales del equipo de QA]

- [Nota 1]
- [Nota 2]
- [Nota 3]

---

## HISTORIAL DE CAMBIOS

| Version | Fecha | Autor | Cambios realizados |
|---|---|---|---|
| 1.0 | [DD/MM/AAAA] | [Nombre] | Creacion inicial |
| | | | |

---

## APROBACIONES

| Rol | Nombre | Fecha | Firma |
|---|---|---|---|
| QA Lead | [Nombre] | [Fecha] | ______ |
| Product Owner | [Nombre] | [Fecha] | ______ |
| Tech Lead | [Nombre] | [Fecha] | ______ |

---


