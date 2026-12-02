# Se construye desde la RAIZ del repo (context: .), para poder copiar tambien
# el modulo de tickets de Persona B y los datos de prueba.
FROM python:3.11-slim
WORKDIR /app
COPY servicio_iot/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY servicio_iot/app ./app
COPY servicio_iot/tablero ./tablero
COPY chatbot_ia/tickets.py chatbot_ia/esquema_ticket.py ./chatbot_ia/
COPY data ./data
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
