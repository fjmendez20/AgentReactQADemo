# Historia de Usuario — Inicio de Sesión en LinkedIn

## Descripción

**Como** usuario registrado  
**Quiero** iniciar sesión en la plataforma LinkedIn  
**Para** acceder a mi perfil profesional y aprovechar las funcionalidades de la red.

---

## Elementos de la HU

| Elemento | Detalle |
|---|---|
| **Rol** | Usuario registrado en LinkedIn |
| **Acción** | Iniciar sesión con correo electrónico y contraseña |
| **Motivo / Beneficio** | Acceder al perfil profesional y funcionalidades de la red |

---

## Criterios de Aceptación

1. El usuario debe ingresar correo electrónico y contraseña válidos para iniciar sesión.
2. Al autenticarse correctamente, debe redirigirse a la pantalla principal (feed) de LinkedIn.
3. Mostrar un mensaje de error claro si las credenciales son incorrectas.
4. Bloquear temporalmente la cuenta tras varios intentos fallidos y requerir verificación adicional.

---

## Escenarios de Prueba (Gherkin)

### Escenario 1: Inicio de sesión exitoso

```gherkin
Given que el usuario está en la pantalla de inicio de sesión de LinkedIn
When ingresa un correo electrónico válido y una contraseña correcta
And hace clic en "Iniciar sesión"
Then el sistema autentica al usuario
And redirige a la pantalla principal (feed)
```

### Escenario 2: Credenciales incorrectas

```gherkin
Given que el usuario está en la pantalla de inicio de sesión
When ingresa un correo electrónico o contraseña incorrectos
And hace clic en "Iniciar sesión"
Then el sistema muestra un mensaje de error indicando que las credenciales son inválidas
And el usuario permanece en la pantalla de inicio de sesión
```

### Escenario 3: Bloqueo por intentos fallidos

```gherkin
Given que el usuario ha fallado el inicio de sesión 5 veces consecutivas
When intenta iniciar sesión nuevamente
Then el sistema bloquea temporalmente el acceso a la cuenta
And solicita verificación adicional (por ejemplo, verificación por correo o captcha)
```

### Escenario 4: Campo vacío

```gherkin
Given que el usuario está en la pantalla de inicio de sesión
When deja el campo de correo electrónico o contraseña vacío
And hace clic en "Iniciar sesión"
Then el sistema muestra un mensaje indicando que los campos son obligatorios
And no realiza ninguna llamada al servidor
```

---

## Reglas de Negocio

- La contraseña no debe mostrarse en texto plano; debe tener opción de mostrar/ocultar.
- El correo electrónico debe tener formato válido antes de enviarse al servidor.
- El bloqueo temporal se activa tras **5 intentos fallidos consecutivos**.
- La sesión debe mantenerse activa según la preferencia del usuario ("Recordarme").

---

## Definition of Done

- [ ] Funcionalidad implementada y probada en entornos QA y Staging.
- [ ] Todos los criterios de aceptación validados.
- [ ] Todos los escenarios de prueba ejecutados sin fallas críticas.
- [ ] Sin vulnerabilidades de seguridad en el flujo de autenticación.
- [ ] Revisión de código aprobada por al menos un par.
- [ ] Documentación técnica actualizada.
