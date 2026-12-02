"""Interfaz Streamlit. Ejecutar desde la carpeta chatbot_ia:  streamlit run app.py"""
import streamlit as st

from cadena import procesar
from llm import transcribir
from tickets import registrar_ticket

st.set_page_config(page_title="Soporte de infraestructura", page_icon=None)
st.title("Atención de incidentes de temperatura")

col1, col2 = st.columns(2)
incidente_id = col1.text_input("ID del incidente", "INC-001")
equipo_id = col2.text_input("ID del equipo (de la lectura)", "RACK-01")

st.subheader("1. Nota del encargado")
audio = st.audio_input("Graba una nota corta (opcional)")
texto = st.text_area("O escribe/edita el texto",
                     value=st.session_state.get("texto", "El rack RACK-01 llegó a 31,2 grados"))

if audio is not None and st.button("Transcribir audio"):
    with st.spinner("Transcribiendo..."):
        st.session_state["texto"] = transcribir(audio.getvalue())
    st.rerun()

if st.button("Procesar con IA"):
    try:
        with st.spinner("Consultando el modelo..."):
            payload, clasif, accion, ficha = procesar(texto, incidente_id, equipo_id)
        st.session_state["resultado"] = (payload, clasif, accion, ficha)
    except Exception as e:
        st.session_state.pop("resultado", None)
        st.error(f"No se pudo generar un JSON válido: {e}")

if "resultado" in st.session_state:
    payload, clasif, accion, ficha = st.session_state["resultado"]
    st.subheader("2. Resultado")
    st.json(payload.model_dump())
    st.write(f"**Clasificación:** {clasif}")
    st.write(f"**Acción sugerida:** {accion}")
    if ficha is None:
        st.warning("El equipo no tiene una ficha válida (no encontrada o incompleta): irá a revisión, no se creará ticket.")

    st.subheader("3. Aprobación humana")
    aprobador = st.text_input("Nombre de quien aprueba")
    if st.button("Aprobar y registrar"):
        try:
            res = registrar_ticket(payload.model_dump(), aprobador)
            if res["estado"] == "CREADO":
                st.success(f"Resultado: {res['estado']}")
            else:
                st.warning(f"Resultado: {res['estado']}")
            st.json(res)
        except PermissionError as e:
            st.error(str(e))
