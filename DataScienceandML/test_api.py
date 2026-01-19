import pandas as pd
import requests
import json
import time


API_URL = "http://127.0.0.1:8000/predict_supply"
INPUT_FILE = "to_predict.csv"
OUTPUT_FILE = "resultado_final_con_api.csv"

# Pronosticos obtenidos en el Paso 1 (Mayo, Junio, Julio)
# Copiamos los valores exactos que nos dio el modelo Holt-Winters
FORECASTS = [1178.61, 1317.33, 1565.62]

def run_integration_test():
    
    try:
        df = pd.read_csv(INPUT_FILE, delimiter=',') 
    except FileNotFoundError:
        print(f"Error: No se encuentra el archivo {INPUT_FILE}")
        return

    # Limpieza basica de columnas numericas
    df['Charges'] = pd.to_numeric(df['Charges'], errors='coerce').fillna(0)
    
    # Listas para guardar resultados
    predicted_classes = []
    confidences = []

    print(f"Procesando {len(df)} registros")

    # iteramos y vamos a consultar a la API
    for index, row in df.iterrows():
        # Asignamos la demanda pronosticada correspondiente al mes (0->Mayo, 1->Junio, etc.)
        demand_val = FORECASTS[index] if index < len(FORECASTS) else 0
        
        # Construir el payload exactamente como lo esperamos 
        payload = {
            "SeniorCity": int(row['SeniorCity']),
            "Partner": str(row['Partner']),
            "Dependents": str(row['Dependents']),
            "Service1": str(row['Service1']),
            "Service2": str(row['Service2']),
            "Security": str(row['Security']),
            "OnlineBackup": str(row['OnlineBackup']),
            "DeviceProtection": str(row['DeviceProtection']),
            "TechSupport": str(row['TechSupport']),
            "Contract": str(row['Contract']),
            "PaperlessBilling": str(row['PaperlessBilling']),
            "PaymentMethod": str(row['PaymentMethod']),
            "Charges": float(row['Charges']),
            "Demand": float(demand_val) # inyectamos el pronostico justo aca 
        }

        try:
            # Hacemos la peticion POST
            response = requests.post(API_URL, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                pred_class = data['prediction']
                conf = data['confidence']
                
                print(f"ID {row.get('autoID', index)} -> Demanda: {demand_val} -> Pred: {pred_class} ({conf*100:.1f}%)")
                
                # Guardamos resultados
                predicted_classes.append(pred_class)
                confidences.append(conf)
            else:
                print(f"Error API {response.status_code}: {response.text}")
                predicted_classes.append("Error")
                confidences.append(0.0)

        except requests.exceptions.ConnectionError:
            print("rrror: no se puede conectar a la API. ¿Está corriendo uvicorn? xd")
            return

    # 4. Guardamos Resultados Finales
    df['Demand_Forecast'] = FORECASTS[:len(df)]
    df['Predicted_Class'] = predicted_classes
    df['Confidence'] = confidences
    
    # llenamos la columna Class original si estaba vacia
    df['Class'] = predicted_classes

    df.to_csv(OUTPUT_FILE, index=False)
    print(f" resultados guardados en: {OUTPUT_FILE}")

if __name__ == "__main__":
    run_integration_test()