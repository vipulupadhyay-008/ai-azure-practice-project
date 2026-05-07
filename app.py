import streamlit as st
import time
import io
import tempfile

from PIL import Image

from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
from msrest.authentication import CognitiveServicesCredentials

import azure.cognitiveservices.speech as speechsdk

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Solstice AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# WARM ORGANIC CLAY CSS
# =========================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Nunito:wght@300;400;500;600&display=swap');

    :root {
        --cream: #FAF6EF;
        --warm-white: #F5EFE6;
        --clay: #C1653A;
        --clay-light: #E8956D;
        --clay-dark: #8B3E20;
        --sage: #7A9E7E;
        --sage-dark: #4E7553;
        --sand: #D4B896;
        --charcoal: #2C2C2C;
        --mid-gray: #7A7068;
    }

    html, body, [class*="css"] {
        font-family: 'Nunito', sans-serif;
        background-color: var(--cream);
        color: var(--charcoal);
    }

    .stApp {
        background-color: var(--cream);
        background-image:
            radial-gradient(circle at 15% 20%, rgba(193,101,58,0.06) 0%, transparent 40%),
            radial-gradient(circle at 85% 80%, rgba(122,158,126,0.08) 0%, transparent 40%);
    }

    header, footer, [data-testid="stToolbar"] { display: none !important; }

    /* ---- SIDEBAR ---- */
    [data-testid="stSidebar"] {
        background-color: #F0E9DF;
        border-right: 1px solid var(--sand);
    }

    .sidebar-brand {
        padding: 10px 0 25px 0;
        border-bottom: 1px solid var(--sand);
        margin-bottom: 25px;
    }

    .sidebar-logo {
        font-family: 'Lora', serif;
        font-size: 32px;
        font-weight: 600;
        color: var(--clay-dark);
        line-height: 1.1;
    }

    .sidebar-tagline {
        font-size: 12px;
        color: var(--mid-gray);
        font-style: italic;
        font-family: 'Lora', serif;
        margin-top: 5px;
    }

    .nav-label {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 2px;
        color: var(--mid-gray);
        margin-bottom: 10px;
        font-weight: 600;
    }

    /* ---- MAIN CONTENT ---- */
    .page-header {
        margin-bottom: 35px;
    }

    .page-eyebrow {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 3px;
        color: var(--sage-dark);
        font-weight: 600;
        margin-bottom: 8px;
    }

    .page-title {
        font-family: 'Lora', serif;
        font-size: 48px;
        font-weight: 600;
        color: var(--charcoal);
        line-height: 1.1;
        margin-bottom: 8px;
    }

    .page-desc {
        font-size: 15px;
        color: var(--mid-gray);
        font-style: italic;
        font-family: 'Lora', serif;
    }

    /* ---- CARDS ---- */
    .organic-card {
        background: #FFFFFF;
        border: 1px solid #E8DDD0;
        border-radius: 20px;
        padding: 32px;
        box-shadow: 0 4px 20px rgba(44,44,44,0.06);
        margin-bottom: 16px;
    }

    .card-eyebrow {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 2.5px;
        color: var(--clay);
        font-weight: 700;
        margin-bottom: 6px;
    }

    .card-title {
        font-family: 'Lora', serif;
        font-size: 20px;
        color: var(--charcoal);
        margin-bottom: 20px;
        padding-bottom: 12px;
        border-bottom: 1.5px solid #F0E9DF;
    }

    /* ---- OUTPUT BOX ---- */
    .organic-output {
        background: var(--warm-white);
        border: 1.5px solid #E8DDD0;
        border-radius: 14px;
        padding: 22px;
        color: var(--charcoal);
        font-size: 14px;
        line-height: 1.9;
        height: 260px;
        overflow-y: auto;
        font-family: 'Nunito', sans-serif;
    }

    .organic-output::-webkit-scrollbar { width: 5px; }
    .organic-output::-webkit-scrollbar-track { background: #F0E9DF; border-radius: 10px; }
    .organic-output::-webkit-scrollbar-thumb { background: var(--sand); border-radius: 10px; }

    .empty-state {
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: var(--sand);
        font-style: italic;
        font-family: 'Lora', serif;
        font-size: 15px;
        gap: 10px;
    }

    /* ---- BUTTONS ---- */
    .stButton>button, .stDownloadButton>button {
        background: var(--clay) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 50px !important;
        font-family: 'Nunito', sans-serif !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        letter-spacing: 0.5px !important;
        padding: 14px 0 !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 6px 18px rgba(193,101,58,0.25) !important;
    }

    .stButton>button:hover, .stDownloadButton>button:hover {
        background: var(--clay-dark) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 25px rgba(139,62,32,0.3) !important;
    }

    /* ---- FILE UPLOADER ---- */
    [data-testid="stFileUploadDropzone"] {
        background-color: var(--warm-white);
        border: 2px dashed var(--sand);
        border-radius: 16px;
    }

    [data-testid="stFileUploadDropzone"]:hover {
        border-color: var(--clay-light);
        background-color: #FFF5EE;
    }

    /* ---- SELECTBOX (SIDEBAR NAV) ---- */
    [data-testid="stSelectbox"] > div > div {
        background: #FFFFFF !important;
        border: 1.5px solid var(--sand) !important;
        border-radius: 12px !important;
        color: var(--charcoal) !important;
    }

    /* ---- METRICS ---- */
    [data-testid="stMetricValue"] {
        color: var(--clay-dark);
        font-family: 'Lora', serif;
        font-size: 28px;
    }

    [data-testid="stMetricLabel"] {
        color: var(--mid-gray);
        font-size: 11px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    /* ---- TEXT AREA ---- */
    .stTextArea textarea {
        background: var(--warm-white) !important;
        border: 1.5px solid #E8DDD0 !important;
        border-radius: 14px !important;
        color: var(--charcoal) !important;
        font-family: 'Nunito', sans-serif !important;
        font-size: 14px !important;
    }

    .stTextArea textarea:focus {
        border-color: var(--clay-light) !important;
        box-shadow: 0 0 0 3px rgba(193,101,58,0.1) !important;
    }

    /* ---- STATUS PILL ---- */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(122,158,126,0.12);
        border: 1px solid rgba(122,158,126,0.3);
        border-radius: 50px;
        padding: 6px 14px;
        font-size: 12px;
        color: var(--sage-dark);
        font-weight: 600;
    }

    .dot-green {
        width: 7px; height: 7px;
        background: var(--sage-dark);
        border-radius: 50%;
        display: inline-block;
        animation: breathe 2.5s ease-in-out infinite;
    }

    @keyframes breathe {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.5; transform: scale(0.8); }
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# AZURE CLIENT INITIALIZATION
# =========================================================
try:
    endpoint = st.secrets["AZURE_ENDPOINT"]
    api_key = st.secrets["AZURE_API_KEY"]
    speech_key = st.secrets["AZURE_SPEECH_KEY"]
    speech_region = st.secrets["AZURE_SPEECH_REGION"]

    vision_client = ComputerVisionClient(
        endpoint,
        CognitiveServicesCredentials(api_key)
    )
except Exception:
    st.error("Configuration needed — add Azure credentials to st.secrets.")
    st.stop()

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">Solstice<br>AI</div>
        <div class="sidebar-tagline">Thoughtful intelligence, naturally.</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="nav-label">Navigate</div>', unsafe_allow_html=True)

    nav = st.selectbox(
        "Module",
        ["🔍  Read Document", "🎧  Transcribe Audio", "🌱  Grow a Voice"],
        label_visibility="collapsed"
    )

    st.markdown("<br>" * 3, unsafe_allow_html=True)
    st.markdown("""
    <div class="status-pill">
        <span class="dot-green"></span> Azure Connected
    </div>
    """, unsafe_allow_html=True)

# =========================================================
# MODULE 1: OCR
# =========================================================
if nav == "🔍  Read Document":
    st.markdown("""
    <div class="page-header">
        <div class="page-eyebrow">Document Intelligence</div>
        <div class="page-title">Read & Extract</div>
        <div class="page-desc">Upload any image — let Solstice read the words within.</div>
    </div>
    """, unsafe_allow_html=True)

    col_in, col_out = st.columns([1, 1.4], gap="large")

    with col_in:
        st.markdown('<div class="organic-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-eyebrow">Upload</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Your Document</div>', unsafe_allow_html=True)

        image_file = st.file_uploader("Choose image", type=["png", "jpg", "jpeg", "bmp"], label_visibility="collapsed")

        if image_file:
            st.image(image_file, use_container_width=True)
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            c1.metric("Size", f"{image_file.size / 1024:.1f} KB")
            c2.metric("Type", image_file.type.split('/')[-1].upper())
            st.markdown("<br>", unsafe_allow_html=True)
            execute_ocr = st.button("Extract Text ✦")

        st.markdown('</div>', unsafe_allow_html=True)

    with col_out:
        st.markdown('<div class="organic-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-eyebrow">Results</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Extracted Content</div>', unsafe_allow_html=True)

        if image_file and 'execute_ocr' in locals() and execute_ocr:
            with st.spinner("Reading your document..."):
                try:
                    response = vision_client.read_in_stream(io.BytesIO(image_file.read()), raw=True)
                    op_id = response.headers["Operation-Location"].split("/")[-1]

                    while True:
                        result = vision_client.get_read_result(op_id)
                        if result.status not in [OperationStatusCodes.running, OperationStatusCodes.not_started]:
                            break
                        time.sleep(0.5)

                    lines = []
                    if result.status == OperationStatusCodes.succeeded:
                        for page in result.analyze_result.read_results:
                            for line in page.lines:
                                lines.append(line.text)

                    full_text = "\n".join(lines)
                    st.markdown(f'<div class="organic-output">{full_text}</div>', unsafe_allow_html=True)
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.download_button("Save as Text File ↓", full_text, file_name="solstice_extract.txt")

                except Exception as e:
                    st.error(f"Something went wrong: {e}")
        else:
            st.markdown('<div class="organic-output"><div class="empty-state">✦<br>Your extracted text will appear here</div></div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# MODULE 2: STT
# =========================================================
elif nav == "🎧  Transcribe Audio":
    st.markdown("""
    <div class="page-header">
        <div class="page-eyebrow">Speech Recognition</div>
        <div class="page-title">Transcribe Audio</div>
        <div class="page-desc">Upload a voice recording and receive a clean transcript.</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="organic-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-eyebrow">Upload</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Audio File</div>', unsafe_allow_html=True)

    audio_file = st.file_uploader("Choose .wav file", type=["wav"], label_visibility="collapsed")

    if audio_file:
        st.audio(audio_file)
        st.markdown("<br>", unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            process_audio = st.button("Transcribe Now ✦")

        if process_audio:
            with st.spinner("Listening carefully..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    tmp.write(audio_file.read())
                    tmp_path = tmp.name

                try:
                    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)
                    audio_config = speechsdk.audio.AudioConfig(filename=tmp_path)
                    recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
                    stt_result = recognizer.recognize_once()

                    if stt_result.reason == speechsdk.ResultReason.RecognizedSpeech:
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown('<div class="card-eyebrow">Transcript</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="organic-output" style="height:auto;min-height:120px;">{stt_result.text}</div>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.download_button("Save Transcript ↓", stt_result.text, file_name="solstice_transcript.txt")
                    else:
                        st.error("Couldn't recognize speech — please try a clearer audio file.")
                except Exception as e:
                    st.error(f"Error: {e}")

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# MODULE 3: TTS
# =========================================================
else:
    st.markdown("""
    <div class="page-header">
        <div class="page-eyebrow">Speech Synthesis</div>
        <div class="page-title">Grow a Voice</div>
        <div class="page-desc">Type words and let Solstice breathe life into them.</div>
    </div>
    """, unsafe_allow_html=True)

    col_txt, col_aud = st.columns([1.4, 1], gap="large")

    with col_txt:
        st.markdown('<div class="organic-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-eyebrow">Text Input</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">What should be spoken?</div>', unsafe_allow_html=True)

        user_text = st.text_area("Enter text:", height=220, label_visibility="collapsed", placeholder="Write anything here...")
        st.markdown("<br>", unsafe_allow_html=True)
        synth_btn = st.button("Create Audio ✦")

        st.markdown('</div>', unsafe_allow_html=True)

    with col_aud:
        st.markdown('<div class="organic-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-eyebrow">Result</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Your Audio</div>', unsafe_allow_html=True)

        if synth_btn and user_text.strip():
            with st.spinner("Crafting your audio..."):
                try:
                    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)
                    speech_config.speech_synthesis_voice_name = "en-US-JennyNeural"
                    out_filename = "solstice_voice.wav"
                    audio_config = speechsdk.audio.AudioOutputConfig(filename=out_filename)
                    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)
                    synthesizer.speak_text_async(user_text).get()

                    audio_data = open(out_filename, "rb").read()
                    st.success("Your audio is ready ✦")
                    st.audio(audio_data, format="audio/wav")
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.download_button("Download Audio ↓", audio_data, file_name=out_filename)

                except Exception as e:
                    st.error(f"Error: {e}")
        elif synth_btn:
            st.warning("Please write some text first.")
        else:
            st.markdown('<div class="organic-output" style="height:220px;"><div class="empty-state">✦<br>Your audio will appear here</div></div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
