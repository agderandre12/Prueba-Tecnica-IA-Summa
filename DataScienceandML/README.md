
Solución técnica integral para la prediccion de demanda y clasificacion de inventario (Alpha/Betha) utilizando modelos de Series de Tiempo y Machine Learning, expuestos a traves de una API REST

## 🚀 Arquitectura de la Solución

El proyecto se divide en tres modulos estratégicos:

1.  **Forecasting (Series de Tiempo):** - Modelo: **Holt-Winters con Estacionalidad Multiplicativa**.
    - Razón: Detecta patrones estacionales complejos incluso ante cambios de régimen en la demanda histórica.
    - Output: Pronóstico de demanda para Q2 2022.

2.  **Clasificación:**
    - Modelo: **XGBoost Classifier**.
    - Estrategia: Optimización con `scale_pos_weight` para mitigar el desbalance de clases y priorizar el Recall de la clase crítica 'Betha'.
    - Pipeline: Scikit-Learn Pipeline para encapsular preprocesamiento (OneHotEncoding, Scaling) y asegurar inferencia robusta.

3.  **Backend (API):**
    - Framework: **FastAPI** (Asíncrono, Validación Pydantic).
    - Diseño: Carga de modelos en memoria al inicio (Singleton pattern) para baja latencia.
