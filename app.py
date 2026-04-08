with open('app.py', 'w') as f:
    f.write('''
import streamlit as st
import google.generativeai as genai
import PyPDF2
import pandas as pd
import io
import re

st.set_page_config(page_title="Centro Impiego - AI Matcher", layout="wide")

def estrai_punteggio(testo):
    numeri = re.findall(r'(\d+)', testo)
    return int(numeri[0]) if numeri else 0

st.title("🏛️ Portale Matching Candidati")
st.markdown("Analisi massiva automatizzata CV vs Offerte di Lavoro")

with st.sidebar:
    st.header("Configurazione")
    api_key = st.text_input("Inserisci API Key Gemini:", type="password")
    st.info("Il sistema selezionerà automaticamente il miglior modello disponibile.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📁 Database Curricula")
    uploaded_files = st.file_uploader("Carica PDF (anche multipli)", type="pdf", accept_multiple_files=True)

with col2:
    st.subheader("📝 Dettagli Offerta")
    job_description = st.text_area("Incolla qui l'annuncio:", height=200)

if st.button("🚀 Avvia Screening Massivo"):
    if not api_key or not uploaded_files or not job_description:
        st.error("Mancano dati!")
    else:
        try:
            genai.configure(api_key=api_key)
            
            # --- MODIFICA CRUCIALE: Scelta automatica del modello ---
            modelli_disponibili = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            nome_modello = modelli_disponibili[0] if modelli_disponibili else 'models/gemini-1.5-flash-latest'
            model = genai.GenerativeModel(nome_modello)
            # -------------------------------------------------------

            progress_bar = st.progress(0)
            risultati_per_tabella = []
            
            for i, uploaded_file in enumerate(uploaded_files):
                reader = PyPDF2.PdfReader(uploaded_file)
                cv_text = "".join([p.extract_text() for p in reader.pages])
                
                prompt = f"Analizza la compatibilità tecnica. Rispondi SOLO in questo formato: PUNTEGGIO: [numero] | MOTIVAZIONE: [breve]. CV: {cv_text} | Offerta: {job_description}"
                
                response = model.generate_content(prompt)
                testo_risposta = response.text
                punteggio = estrai_punteggio(testo_risposta)
                
                risultati_per_tabella.append({
                    "Candidato": uploaded_file.name,
                    "Compatibilità (%)": punteggio,
                    "Sintesi": testo_risposta
                })
                progress_bar.progress((i + 1) / len(uploaded_files))

            if risultati_per_tabella:
                df = pd.DataFrame(risultati_per_tabella).sort_values(by="Compatibilità (%)", ascending=False)
                st.success(f"✅ Completato usando il modello: {nome_modello}")
                st.dataframe(df, use_container_width=True)
                
                csv = df.to_csv(index=False).encode('utf-16')
                st.download_button("📥 Scarica Report CSV", data=csv, file_name='report.csv', mime='text/csv')
        
        except Exception as e:
            st.error(f"Si è verificato un errore generale: {e}")
    ''')
import streamlit as st
import google.generativeai as genai
import PyPDF2
import pandas as pd
import io
import re

st.set_page_config(page_title="Centro Impiego - AI Matcher", layout="wide")

# --- RECUPERO SICURO DELLA CHIAVE ---
# Streamlit cercherà 'GOOGLE_API_KEY' nei suoi Secrets interni
if "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]
else:
    api_key = None
# ------------------------------------

def estrai_punteggio(testo):
    numeri = re.findall(r'(\d+)', testo)
    return int(numeri[0]) if numeri else 0

st.title("🏛️ Portale Matching Candidati")
st.markdown("Analisi massiva automatizzata CV vs Offerte di Lavoro")

with st.sidebar:
    st.header("Stato Sistema")
    if api_key:
        st.success("✅ Connessione IA Attiva")
    else:
        st.warning("⚠️ Chiave API non configurata nei Secrets")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📁 Database Curricula")
    uploaded_files = st.file_uploader("Carica uno o più PDF", type="pdf", accept_multiple_files=True)

with col2:
    st.subheader("📝 Dettagli Offerta")
    job_description = st.text_area("Incolla qui l'annuncio:", height=200)

if st.button("🚀 Avvia Screening Massivo"):
    if not api_key:
        st.error("Errore: Chiave API non trovata nelle impostazioni del server.")
    elif not uploaded_files or not job_description:
        st.error("Carica i CV e inserisci l'offerta per procedere.")
    else:
        try:
            genai.configure(api_key=api_key)
            modelli_disponibili = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            nome_modello = modelli_disponibili[0] if modelli_disponibili else 'models/gemini-1.5-flash-latest'
            model = genai.GenerativeModel(nome_modello)

            progress_bar = st.progress(0)
            risultati_per_tabella = []
            
            for i, uploaded_file in enumerate(uploaded_files):
                reader = PyPDF2.PdfReader(uploaded_file)
                cv_text = "".join([p.extract_text() for p in reader.pages])
                
                prompt = f"Analizza la compatibilità tecnica. Rispondi SOLO in questo formato: PUNTEGGIO: [numero] | MOTIVAZIONE: [breve]. CV: {cv_text} | Offerta: {job_description}"
                
                response = model.generate_content(prompt)
                testo_risposta = response.text
                punteggio = estrai_punteggio(testo_risposta)
                
                risultati_per_tabella.append({
                    "Candidato": uploaded_file.name,
                    "Compatibilità (%)": punteggio,
                    "Sintesi": testo_risposta
                })
                progress_bar.progress((i + 1) / len(uploaded_files))

            if risultati_per_tabella:
                df = pd.DataFrame(risultati_per_tabella).sort_values(by="Compatibilità (%)", ascending=False)
                st.subheader("📊 Classifica Candidati")
                st.dataframe(df, use_container_width=True)
                
                csv = df.to_csv(index=False).encode('utf-16')
                st.download_button("📥 Scarica Report Excel (CSV)", data=csv, file_name='report_matching.csv', mime='text/csv')
        
        except Exception as e:
            st.error(f"Errore tecnico: {e}")
