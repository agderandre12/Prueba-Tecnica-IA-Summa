# HR Intelligent Agent (MCP Architecture PoC)

> **Prueba de Concepto:** Asistente Virtual para Gestión Humana basado en el Protocolo de Contexto de Modelos (MCP).

## 📋 Descripción del Proyecto
Este proyecto implementa un prototipo de agente conversacional capaz de resolver dudas de empleados. A diferencia de los chatbots tradicionales basados en reglas (`if/else`), este sistema utiliza una arquitectura **Neuro-Simbólica** que combina:
1.  **Capacidad de Razonamiento (Simulada):** El agente "piensa" (Trace reasoning) para determinar la intención del usuario.
2.  **Uso de Herramientas (Tool Use):** Conexión segura y desacoplada a fuentes de datos estructuradas (Excel de Cesantías) siguiendo el estándar **MCP**.