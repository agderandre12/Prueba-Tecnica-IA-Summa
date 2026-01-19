import pandas as pd
import joblib
import os
from fastapi import FastAPI, HTTPException
from src.schemas import SupplyRequest

# Lanzamos
app = FastAPI(
    title="API de Clasificación de Abastecimiento IA",
    description="Servicio predictivo para clasificar stock como Alpha o Betha.",
    version="1.0.0"
)

# Almacenamos el modelo en memoria RAM
model_pipeline = None
label_encoder = None

# Rutas de los archivos
MODEL_PATH = "models/model_xgboost_pipeline.pkl"
ENCODER_PATH = "models/label_encoder.pkl"

@app.on_event("startup")
def load_artifacts():
    
    global model_pipeline, label_encoder
    try:
        if os.path.exists(MODEL_PATH) and os.path.exists(ENCODER_PATH):
            model_pipeline = joblib.load(MODEL_PATH)
            label_encoder = joblib.load(ENCODER_PATH)
            print(" Modelos cargados en memoria.")
        else:
            print(f"No se encuentran los archivos en {MODEL_PATH}")
    except Exception as e:
        print(f"Error al cargar modelos: e {e}")

@app.get("/")
def health_check():
    """Endpoint para verificar que el servicio esta vivo."""
    return {"status": "online", "model_loaded": model_pipeline is not None}

@app.post("/predict_supply")
def predict(request: SupplyRequest):
    """
    Recibe los datos del formulario de abastecimiento y devuelve la clasificación.
    """
    if not model_pipeline or not label_encoder:
        raise HTTPException(status_code=503, detail="El modelo no está disponible.")

    try:
        # Convertir el objeto Pydantic a DataFrame
        input_data = request.dict()
        df_input = pd.DataFrame([input_data])

    
        # El pipeline se encarga de todo el preprocesamiento (OneHot, Scaling)
        prediction_idx = model_pipeline.predict(df_input)[0]
        
        # Decodificar la predicción (0/1 -> Alpha/Betha)
        prediction_label = label_encoder.inverse_transform([prediction_idx])[0]

        # 4. Obtenenemos la probabilidad de certeza (solo para el dato xd)
        probability = model_pipeline.predict_proba(df_input).max()

        return {
            "prediction": prediction_label,
            "confidence": round(float(probability), 4),
            "message": f"El material debe ser gestionado como categoría {prediction_label}"
        }

    except Exception as e:
    
        print(f"Error en predicción: {e}")
        raise HTTPException(status_code=500, detail="Error interno procesando la predicción.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)