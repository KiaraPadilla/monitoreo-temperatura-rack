# Se construye desde la RAIZ del repositorio (ver docker-compose.yml),
# porque la app lee y escribe los CSV de data/ (ficha, tickets y excepciones).
FROM python:3.11-slim
WORKDIR /app
COPY chatbot_ia/requirements.txt chatbot_ia/requirements.txt
RUN pip install --no-cache-dir -r chatbot_ia/requirements.txt
COPY chatbot_ia ./chatbot_ia
COPY data ./data
WORKDIR /app/chatbot_ia
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
