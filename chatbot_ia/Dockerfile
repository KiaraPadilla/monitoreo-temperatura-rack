
FROM python:3.11-slim

WORKDIR /app

# Copiar e instalar dependencias
COPY chatbot_ia/requirements.txt ./chatbot_ia/requirements.txt

RUN pip install --no-cache-dir -r ./chatbot_ia/requirements.txt

# Copiar archivos del chatbot y datos
COPY chatbot_ia/ ./chatbot_ia/
COPY data/ ./data/

# Directorio de ejecución
WORKDIR /app/chatbot_ia

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]

