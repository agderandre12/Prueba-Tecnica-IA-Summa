from pydantic import BaseModel, Field

# Definimos exactamente que esperamos recibir del Front-End
class SupplyRequest(BaseModel):
    # Variables Categoricas normales 
    SeniorCity: int = Field(..., description="0 para No, 1 para Si")
    Partner: str = Field(..., description="Yes / No")
    Dependents: str
    Service1: str
    Service2: str
    Security: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    
    # Variables Numericas
    Charges: float = Field(..., gt=0, description="Cargos mensuales (debe ser mayor a 0)")
    
    # Esta es la variable crítica que pronosticamos en el paso 1
    Demand: float = Field(..., description="Demanda pronosticada para el periodo")

    class Config:
        schema_extra = {
            "example": {
                "SeniorCity": 0,
                "Partner": "Yes",
                "Dependents": "No",
                "Service1": "No",
                "Service2": "No phone service",
                "Security": "No",
                "OnlineBackup": "Yes",
                "DeviceProtection": "No",
                "TechSupport": "No",
                "Contract": "Month-to-month",
                "PaperlessBilling": "Yes",
                "PaymentMethod": "Electronic check",
                "Charges": 29.85,
                "Demand": 1178.61
            }
        }