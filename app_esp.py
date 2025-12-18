# Comentar cada linea para que sirve
import streamlit as st
from textblob import TextBlob
from deep_translator import GoogleTranslator
from streamlit_mic_recorder import speech_to_text

# ============================
# CONFIGURACIÓN BÁSICA
# ============================
st.set_page_config(page_title="NLP en Español", page_icon="🇪🇸")

st.title("🇪🇸 Analizador de Sentimientos con Voz y Texto")
st.markdown("Escribe una frase o **habla por el micrófono**. La IA analizará el sentimiento.")

# ============================
# ESTILOS PARA LA ANIMACIÓN DEL MICRÓFONO
# ============================
st.markdown(
    """
    <style>
    .mic-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .mic-pulse {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        border: 6px solid #ff4b4b;
        box-shadow: 0 0 10px rgba(255, 75, 75, 0.7);
        animation: pulse 1s infinite;
    }
    @keyframes pulse {
        0% {
            transform: scale(0.9);
            opacity: 0.7;
        }
        50% {
            transform: scale(1.1);
            opacity: 1;
        }
        100% {
            transform: scale(0.9);
            opacity: 0.7;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ============================
# MANEJO DE ESTADO: ¿SE ESTÁ GRABANDO?
# ============================
if "grabando" not in st.session_state:
    st.session_state["grabando"] = False

st.subheader("🎤 Ingresar texto por voz")

col1, col2 = st.columns([1, 2])

with col1:
    # Botón para iniciar / reiniciar la grabación
    if st.button("🎙️ Empezar a hablar"):
        st.session_state["grabando"] = True

with col2:
    # Si está en modo grabando, mostramos la animación
    if st.session_state["grabando"]:
        st.markdown(
            """
            <div class="mic-container">
                <div class="mic-pulse"></div>
                <p>🎧 Escuchando... habla y luego pulsa <b>Stop</b> en el control de voz.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# Widget de reconocimiento de voz
voice_text = None
if st.session_state["grabando"]:
    voice_text = speech_to_text(
        language='es-ES',
        use_container_width=True,
        just_once=True,
        key="voice_input"
    )
    # Cuando ya devuelve texto, asumimos que se pulsó Stop
    if voice_text:
        st.session_state["grabando"] = False
        st.success(f"Texto detectado por voz: **{voice_text}**")

# ============================
# ENTRADA POR TEXTO MANUAL
# ============================
st.subheader("📝 Ingresar texto manualmente")

texto_espanol = st.text_area(
    "Ingresa tu texto aquí:",
    value=voice_text if voice_text else "¡Estoy muy feliz de aprender inteligencia artificial!"
)

# ============================
# BOTÓN DE ANÁLISIS
# ============================
if st.button("Analizar Sentimiento"):
    if texto_espanol:
        try:
            # --- PASO 1: TRADUCCIÓN ---
            traductor = GoogleTranslator(source='es', target='en')
            texto_ingles = traductor.translate(texto_espanol)

            st.caption(f"⚙️ Procesado internamente como: *'{texto_ingles}'*")

            # --- PASO 2: ANÁLISIS ---
            blob = TextBlob(texto_ingles)
            polaridad = blob.sentiment.polarity
            subjetividad = blob.sentiment.subjectivity

            st.write("---")
            st.subheader("Resultados:")

            # --- EVALUACIÓN DE SENTIMIENTO ---
            if polaridad > 0.1:
                st.success(f"😊 Positivo (Score: {polaridad:.2f})")
            elif polaridad < -0.1:
                st.error(f"😠 Negativo (Score: {polaridad:.2f})")
            else:
                st.warning(f"😐 Neutral (Score: {polaridad:.2f})")

            st.info(f"🧐 Subjetividad: {subjetividad:.2f} ({(subjetividad * 100):.0f}% opinión)")

        except Exception as e:
            st.error(f"Hubo un error con la traducción o el análisis: {e}")
    else:
        st.warning("Escribe algo o usa la voz para analizar.")
