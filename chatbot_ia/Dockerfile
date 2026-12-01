# Se construye desde la RAIZ del repo (context: .). tickets.py calcula sus rutas
# a partir de la raiz, por eso la imagen replica el diseño /app/chatbot_ia y /app/data.
FROM python:3.11-slim
WORKDIR /app/chatbot_ia
COPY chatbot_ia/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY chatbot_ia/ /app/chatbot_ia/
COPY data /app/data
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
