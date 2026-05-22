# Integración Instagram Messaging API

Este proyecto implementa una integración básica con la API de Instagram de Meta para recibir y responder mensajes directos mediante webhooks. El objetivo es permitir que una aplicación backend pueda actuar como intermediaria entre Instagram y un agente de IA o sistema automatizado de respuestas.

La configuración se basa en el flujo oficial de Meta Developers utilizando una aplicación de tipo Business y la Instagram Messaging API.

## Funcionalidades

* Recepción de mensajes mediante Webhook de Meta
* Respuesta automática a usuarios de Instagram
* Integración con agentes de IA
* Validación de Webhook mediante `META_VERIFY_TOKEN`
* Envío de mensajes utilizando `META_ACCESS_TOKEN`

---

# Requisitos

## Cuenta de Instagram

La cuenta debe ser:

* Profesional (Business o Creator)
* Vinculada a una página de Facebook

## Aplicación de Meta

Debe crearse una aplicación en:

* Meta Developers
* Tipo: Business

La aplicación debe estar en modo Desarrollo durante las pruebas.

---

# Configuración del Webhook

Dentro del panel de Meta Developers:

1. Ir a:

   * Instagram
   * Configuración de la API con inicio de sesión
   * Webhooks

2. Configurar:

   * URL del webhook de la aplicación
   * Token de verificación (`META_VERIFY_TOKEN`)

3. Las suscripciones por defecto suelen ser suficientes para una integración básica.

El backend debe exponer un endpoint GET para la validación inicial del webhook y un endpoint POST para recibir eventos.

Ejemplo:

```http
GET /webhook
POST /webhook
```

---

# Variables de Entorno

Las únicas variables necesarias para una integración básica son:

```env
META_VERIFY_TOKEN=tu_token_de_verificacion
META_ACCESS_TOKEN=tu_access_token
```

No se recomienda subir el archivo `.env` al repositorio. Solo debe versionarse `.env.example` con valores de ejemplo.

---

# Obtención del Access Token

Desde el panel de Instagram Messaging API:

1. Seleccionar la cuenta de Instagram
2. Generar el token de acceso
3. Guardarlo como:

```env
META_ACCESS_TOKEN
```

Este token será utilizado para enviar mensajes mediante la Graph API de Meta.

---

# Configuración Básica de la App de Meta

En la sección:

```text
Configuración de la app > Básica
```

Completar:

* URL de privacidad
* URL de términos
* URL de eliminación de datos
* Email de contacto
* Categoría de aplicación

Ejemplo utilizado en pruebas:

```text
https://creative-fairy-928d21.netlify.app/
https://creative-fairy-928d21.netlify.app/privacidad
https://creative-fairy-928d21.netlify.app/terminos
https://creative-fairy-928d21.netlify.app/eliminacion-datos
```

---

# Envío de Mensajes

Meta proporciona una herramienta de prueba dentro del panel de Instagram Messaging API donde se puede validar la estructura exacta del request necesario para responder mensajes.

La lógica general es:

1. El usuario envía un mensaje al Instagram conectado
2. Meta envía un evento al webhook
3. El backend recibe:

   * ID del usuario
   * contenido del mensaje
4. La aplicación genera una respuesta
5. Se responde utilizando la Graph API

Ejemplo básico:

```bash
curl -X POST \
  "https://graph.instagram.com/v25.0/me/messages" \
  -H "Authorization: Bearer META_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "recipient": {
      "id": "USER_ID"
    },
    "message": {
      "text": "Hola desde la API"
    }
  }'
```

---

# Flujo General de Integración

```text
Usuario Instagram
        ↓
Mensaje Directo
        ↓
Webhook Meta
        ↓
Backend
        ↓
Procesamiento / IA
        ↓
Graph API de Meta
        ↓
Respuesta al usuario
```

---

# Consideraciones Técnicas

* El webhook debe ser accesible públicamente mediante HTTPS
* Meta valida automáticamente el endpoint configurado
* El `META_ACCESS_TOKEN` debe mantenerse privado
* El ID del usuario recibido en el webhook es necesario para responder mensajes
* El backend puede integrarse fácilmente con modelos de IA para automatizar respuestas

---

# Tecnologías Recomendadas

* Node.js / NestJS / Express
* Next.js
* FastAPI
* Ngrok o Cloudflare Tunnel para pruebas locales
* PostgreSQL o MongoDB para persistencia opcional

---

# Referencias

* Meta Developers
* Instagram Messaging API
* Meta Graph API

Basado en el manual técnico básico de integración realizado para pruebas internas.
