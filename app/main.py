import os
import tempfile

import streamlit as st

from app.rag import (
    ask_with_sources,
    build_index,
    extract_pdf_chunks,
    generate_podcast_script,
    generate_quiz,
)
from app.tts import text_to_mp3

st.set_page_config(
    page_title="StudyCast AI",
    page_icon="🎧",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #241247 0%, #0B0713 55%);
        }
        .hero-card {
            padding: 1.25rem 1.5rem;
            border-radius: 16px;
            background: rgba(22, 15, 38, 0.85);
            border: 1px solid rgba(139, 92, 246, 0.35);
            margin-bottom: 1.25rem;
        }
        .source-box {
            padding: 0.75rem 1rem;
            border-radius: 12px;
            background: rgba(139, 92, 246, 0.12);
            border-left: 3px solid #8B5CF6;
            margin-bottom: 0.5rem;
            font-size: 0.92rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if "index" not in st.session_state:
    st.session_state.index = None
if "doc_name" not in st.session_state:
    st.session_state.doc_name = None
if "podcast_text" not in st.session_state:
    st.session_state.podcast_text = ""
if "audio_path" not in st.session_state:
    st.session_state.audio_path = None
if "quiz_items" not in st.session_state:
    st.session_state.quiz_items = []

st.markdown(
    """
    <div class="hero-card">
        <h2 style="margin:0; color:#F3E8FF;">🎧 StudyCast AI</h2>
        <p style="margin:0.35rem 0 0 0; color:#C4B5FD;">
            PDF ders notlarından kaynaklı soru-cevap, dinlenebilir sesli özet ve otomatik test üretici.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Doküman Yükle")
    uploaded_pdf = st.file_uploader("Bir PDF seç", type=["pdf"])
    voice = st.selectbox(
        "Podcast Sesi",
        ["tr-TR-EmelNeural", "tr-TR-AhmetNeural"],
        index=0,
    )

    if uploaded_pdf is not None and st.button("Dokümanı İşle", type="primary", use_container_width=True):
        with st.spinner("PDF okunuyor ve vektör indeksi oluşturuluyor..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(uploaded_pdf.getvalue())
                tmp_path = tmp.name

            try:
                chunks = extract_pdf_chunks(tmp_path)
                if not chunks:
                    st.error("Bu PDF'den metin çıkarılamadı (taranmış görsel olabilir).")
                else:
                    index = build_index(chunks)
                    st.session_state.index = index
                    st.session_state.doc_name = uploaded_pdf.name
                    st.session_state.podcast_text = ""
                    st.session_state.audio_path = None
                    st.session_state.quiz_items = []
                    st.success(f"Hazır: {len(chunks)} parça indekslendi.")
            except Exception as exc:
                st.error(f"İşleme hatası: {exc}")
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

    if st.session_state.doc_name:
        st.caption(f"Aktif dosya: **{st.session_state.doc_name}**")

if st.session_state.index is None:
    st.info("Başlamak için sol menüden bir PDF yükle ve **Dokümanı İşle** butonuna bas.")
    st.stop()

tab_qa, tab_podcast, tab_quiz = st.tabs(
    ["💬 Kaynaklı Soru-Cevap", "🎙️ Sesli Özet (Podcast)", "📝 Otomatik Test"]
)

with tab_qa:
    question = st.text_input("Notlarla ilgili bir soru sor:")
    if st.button("Yanıtla", type="primary") and question.strip():
        with st.spinner("Kaynaklar taranıyor..."):
            try:
                result = ask_with_sources(st.session_state.index, question.strip())
                st.markdown("### Yanıt")
                st.write(result["answer"])

                if result["sources"]:
                    st.markdown("### Kullanılan Kaynak Parçalar")
                    for src in result["sources"]:
                        st.markdown(
                            f'<div class="source-box"><strong>Sayfa {src["page"]}</strong> '
                            f'(benzerlik: {src["score"]:.2f})<br>{src["text"][:350]}...</div>',
                            unsafe_allow_html=True,
                        )
            except Exception as exc:
                st.error(f"Soru-cevap hatası: {exc}")

with tab_podcast:
    if st.button("Podcast Metni ve MP3 Oluştur", type="primary"):
        with st.spinner("Sesli özet hazırlanıyor..."):
            try:
                script = generate_podcast_script(st.session_state.index)
                audio_path = text_to_mp3(script, voice=voice)
                st.session_state.podcast_text = script
                st.session_state.audio_path = audio_path
            except Exception as exc:
                st.error(f"Sesli özet hatası: {exc}")

    if st.session_state.audio_path and os.path.exists(st.session_state.audio_path):
        st.audio(st.session_state.audio_path, format="audio/mp3")
    if st.session_state.podcast_text:
        with st.expander("Podcast Metnini Gör"):
            st.write(st.session_state.podcast_text)

with tab_quiz:
    num_q = st.slider("Soru sayısı", min_value=3, max_value=10, value=5)
    if st.button("Test Üret", type="primary"):
        with st.spinner("Çoktan seçmeli sorular hazırlanıyor..."):
            try:
                st.session_state.quiz_items = generate_quiz(st.session_state.index, num_questions=num_q)
            except Exception as exc:
                st.error(f"Test üretme hatası: {exc}")

    for i, item in enumerate(st.session_state.quiz_items, start=1):
        st.markdown(f"**Soru {i} (Sayfa {item.get('page', '?')}):** {item.get('question', '')}")
        options = item.get("options", [])
        choice = st.radio(
            f"Cevabın ({i})",
            options,
            key=f"q_{i}",
            index=None,
        )
        if choice:
            correct_prefix = str(item.get("answer", "")).strip()[:1].upper()
            if choice.strip().startswith(correct_prefix):
                st.success("Doğru!")
            else:
                st.warning(f"Doğru seçenek: {item.get('answer', '')}")
        st.divider()