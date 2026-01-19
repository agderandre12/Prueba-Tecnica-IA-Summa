import pandas as pd
import re
import json
import os

# SERVIDOR MCP (Capa de Datos - Excel Nativo)
class CesantiasMCPServer:
    """
    Simula la herramienta que conecta el LLM con el archivo Excel corporativo.
    """
    def __init__(self, filepath):
        self.filepath = filepath
        self.df = None
        self._load_data()

    def _load_data(self):
        try:
            # dtype={'Documento': str} asegura que las cédulas no pierdan ceros o se vuelvan notación científica.
            self.df = pd.read_excel(self.filepath, engine='openpyxl')
            
            # Data Cleaning
            self.df.columns = [str(c).strip().lower() for c in self.df.columns]
            
                        # El archivo puede venir como 'Censatias', 'Cesantias', 'Valor', etc.
            rename_map = {
                'censatias': 'cesantias', # Typo comun en el archivo entregado
                'documento ': 'documento'
            }
            self.df.rename(columns=rename_map, inplace=True)
            
            # Asegurar que la columna 'documento" sea texto limpio
            if 'documento' in self.df.columns:
                self.df['documento'] = self.df['documento'].astype(str).str.strip().str.replace('.0', '', regex=False)
            
            print(f"   Columnas detectadas: {list(self.df.columns)}")
            
        except Exception as e:
            print("Si esto sale, installa: pip install openpyxl'")

    def query_severance(self, document_id: str):
        """
        [TOOL] Busca cesantías por ID.
        Retorna un diccionario estructurado (Protocolo MCP).
        """
        if self.df is None: 
            return {"found": False, "message": "Base de datos desconectada"}
        
        if 'documento' not in self.df.columns:
             return {"found": False, "message": "El archivo Excel no tiene columna 'Documento'."}

        # Busqueda exacta
        result = self.df[self.df['documento'] == str(document_id)]
        
        if not result.empty:
            rec = result.iloc[0]
            # Manejo seguro de valores nulos o NaN
            monto = rec.get('cesantias', 0)
            fecha = rec.get('mes', 'Sin fecha')
            return {
                "found": True, 
                "monto": monto if pd.notna(monto) else 0, 
                "fecha_corte": str(fecha)
            }
        else:
            return {"found": False, "message": "ID no encontrado"}


#  El Cerebro - Lógica ReAct
class HRAgent:
    def __init__(self, tool_server):
        self.tool_server = tool_server

    def process_query(self, user_query):
        trace = []
        trace.append(f"👤 USUARIO: '{user_query}'")
        
        # PERCEPCIÓN E INTENCIÓN
        query_lower = user_query.lower()
        
        # Detectar intencion por palabras clave (simulando un clasificador)
        intent_check = any(w in query_lower for w in ['cesant', 'valor', 'saldo', 'cuanto tengo'])
        is_greeting = any(w in query_lower for w in ['hola', 'buenos', 'dias', 'quien eres'])
        
        # Detectar entidades (Cedulas/IDs de 5 a 12 dígitos)
        extracted_id_match = re.search(r'\b(\d{5,12})\b', user_query)
        extracted_id = extracted_id_match.group(1) if extracted_id_match else None
        
        action = "KNOWLEDGE"
        thought = "PENSAMIENTO: "

        if intent_check and extracted_id:
            thought += f"Intención clara de consulta de saldo. ID detectado ({extracted_id}). Ejecutaré herramienta de Excel."
            action = "TOOL_EXCEL"
        elif intent_check and not extracted_id:
            thought += "El usuario quiere saber saldo, pero NO dio su cédula. Debo preguntar por ella."
            action = "ASK_ID"
        elif is_greeting:
            thought += "Es una interacción social. Responderé con el script de bienvenida."
            action = "GREET"
        else:
            thought += "Pregunta fuera de mi acceso a datos. Responderé con conocimiento general de RRHH."
            action = "KNOWLEDGE"

        trace.append(thought)

        #  EJECUCIÓN
        final_response = ""

        if action == "TOOL_EXCEL":
            trace.append(f" ACCIÓN: Consultando Excel para ID {extracted_id}...")
            data = self.tool_server.query_severance(extracted_id)
            trace.append(f"   Resultado Tool: {json.dumps(data, default=str)}")

            if data['found']:
                try:
                    monto_fmt = "${:,.0f}".format(data['monto']).replace(",", ".")
                except:
                    monto_fmt = str(data['monto'])
                
                final_response = f"He verificado en el archivo de control. Para el documento {extracted_id}, las cesantías causadas son {monto_fmt}, con fecha de corte {data['fecha_corte']}."
            else:
                final_response = f"Busqué el documento {extracted_id} en el archivo maestro, pero no encontré registros asociados. Por favor verifica si el número es correcto."

        elif action == "ASK_ID":
            final_response = "Para consultar el valor de tus cesantías causadas, por favor indícame tu número de documento de identidad."

        elif action == "GREET":
            final_response = "¡Hola! Soy el Agente Virtual de Gestión Humana. Estoy conectado al archivo de novedades para responder tus dudas sobre cesantías."

        elif action == "KNOWLEDGE":
            final_response = "Entendido. Como asistente de RRHH, te informo que las cesantías son una prestación social equivalente a un mes de salario por año laborado. ¿Deseas consultar tu saldo?"

        trace.append(f"🤖 RESPUESTA: {final_response}")
        trace.append("-" * 60)
        return "\n".join(trace)

# 3. EJECUCIÓN (MAIN)
if __name__ == "__main__":
    FILE_NAME = 'cesancias_causadas.xlsx' 
    
    # Iniciar Servidor MCP
    server = CesantiasMCPServer(FILE_NAME)
    
    # Iniciar Agente
    agent = HRAgent(server)
    
    # Preguntas de prueba
    test_questions = [
        "Hola, buenos días, ¿quién eres?",
        "Necesito saber mis cesantías, soy el 124473",
        "Quiero ver las cesantías del usuario 999666999",
        "¿Qué son las cesantías?"
    ]
    
    reporte = "--- REPORTE DE POC: AGENTE RRHH (ARQUITECTURA MCP) ---\n\n"
    
    for q in test_questions:
        print(f"Procesando: {q}...")
        reporte += agent.process_query(q) + "\n"
        
    # Guardar reporte
    with open("reporte_final_agente.txt", "w", encoding="utf-8") as f:
        f.write(reporte)
        
    print("\n  Revisa el archivo 'reporte_final_agente.txt'.")