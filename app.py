import streamlit as st
import pytesseract
from PIL import Image
import cv2
import numpy as np
import time

# 🔧 CORRECCIÓN 2: Le decimos a Python exactamente dónde está Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Configuración de la página
st.set_page_config(page_title="Sistema KYC - Fintech", layout="wide")

def analizar_autenticidad(imagen_pil):
    """
    Analiza la imagen buscando posibles indicios de fraude.
    1. Verifica el nivel de nitidez (blur).
    2. Busca un rostro en el documento.
    """
    img_array = np.array(imagen_pil.convert('RGB'))
    img_cv2 = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2GRAY)
    
    # Prueba 1: Detección de desenfoque
    nivel_nitidez = cv2.Laplacian(gray, cv2.CV_64F).var()
    es_nitida = nivel_nitidez > 100.0 
    
    # Prueba 2: Detección de rostro
    face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    rostros = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    tiene_rostro = len(rostros) > 0
    
    return es_nitida, nivel_nitidez, tiene_rostro

st.title("🛡️ Validación KYC Automatizada")

# --- Nuevos cambios: Layout en columnas y Selector de entrada ---
col1, col2 = st.columns(2)

with col1:
    st.write("Selecciona el método de entrada:")
    metodo = st.radio("Método:", ["Cargar Archivo", "Cámara en Vivo"])
    
    if metodo == "Cargar Archivo":
        archivo_subido = st.file_uploader("Cargar Documento", type=["png", "jpg", "jpeg"])
    else:
        archivo_subido = st.camera_input("Capturar Documento")

imagen = None
if archivo_subido is not None:
    imagen = Image.open(archivo_subido)

# --- Mostrar imagen en la columna 2 ---
with col2:
    if imagen is not None:
        st.image(imagen, caption="Documento Cargado", use_container_width=True)

# --- Lógica de procesamiento ---
if imagen is not None:
    if st.button("Iniciar Análisis KYC"):
        # Nueva funcionalidad: Barra de progreso
        progreso = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progreso.progress(i + 1)
        
        with st.spinner("Analizando documento mediante IA..."):
            
            # 1. Extracción de Texto (OCR)
            try:
                texto_extraido = pytesseract.image_to_string(imagen, lang='spa+eng')
            except Exception as e:
                st.error(f"Error en OCR: {e}")
                texto_extraido = ""
                
            # 2. Análisis de Autenticidad
            es_nitida, nivel_nitidez, tiene_rostro = analizar_autenticidad(imagen)
            
            # 3. Reglas de Dictamen
            aprobado = es_nitida and tiene_rostro and len(texto_extraido.strip()) > 10
            
            st.markdown("---")
            st.subheader("📋 Resultados del Dictamen")
            
            if aprobado:
                st.success("✅ DOCUMENTO APROBADO: Perfil verificado correctamente.")
            else:
                st.error("❌ DOCUMENTO RECHAZADO: Posible suplantación o imagen inválida.")
                
            st.markdown("### Detalles Técnicos")
            
            res_col1, res_col2 = st.columns(2)
            
            with res_col1:
                st.write("**Pruebas de Seguridad:**")
                st.write(f"- Nitidez: {'Pasa' if es_nitida else 'Falla'} (Puntaje: {nivel_nitidez:.2f})")
                st.write(f"- Detección de Rostro: {'Pasa' if tiene_rostro else 'Falla'}")
                
            with res_col2:
                st.write("**Texto Extraído:**")
                with st.expander("Ver datos OCR"):
                    st.text(texto_extraido if texto_extraido.strip() else "No se detectó texto.")