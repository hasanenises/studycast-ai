"""StudyCast AI — Streamlit application."""
from __future__ import annotations

from pathlib import Path
import sys

# Streamlit's script directory can be app/ rather than the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from app.rag import (ask_with_sources, build_index, demo_chunks, extract_pdf_chunks,
                     generate_podcast_script, generate_quiz, sample_chunks, StudyCastError)
from app.tts import VOICES, text_to_mp3

st.set_page_config(page_title="StudyCast AI", page_icon="🎧", layout="wide")
DEFAULTS = {"index": None, "doc_name": None, "doc_version": 0, "qa_result": None,
            "qa_question": "", "podcast_text": "", "audio": None, "quiz_items": [],
            "quiz_version": 0, "quiz_submitted": False, "quiz_answers": []}
for key, default in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default


def reset_document(index=None, name=None):
    st.session_state.update(index=index, doc_name=name,
                            doc_version=st.session_state.doc_version + 1,
                            qa_result=None, qa_question="", podcast_text="", audio=None,
                            quiz_items=[], quiz_version=st.session_state.quiz_version + 1,
                            quiz_submitted=False, quiz_answers=[])


def error_message(prefix, error):
    # Provider exceptions may contain request content or credentials; avoid showing them.
    if isinstance(error, StudyCastError):
        st.error(f"{prefix}: {error}")
    else:
        st.error(f"{prefix}. Dosyayı, bağlantıyı veya API yapılandırmanı kontrol edip tekrar dene.")


st.title("🎧 StudyCast AI")
st.caption("Ders notlarını oku, kaynakları keşfet, dinle ve kendini test et.")
st.divider()

with st.sidebar:
    st.header("Çalışma alanı")
    mode = st.radio("İşlem modu", ["Yerel · ücretsiz", "Gemini · yapay zekâ"])
    cloud = mode.startswith("Gemini")
    api_key = ""
    consent = False
    if cloud:
        st.caption("Gemini seçilirse PDF metin parçaları ve sorular Google'a gönderilir. "
                   "API kotası ve ücretlendirme hesabına bağlıdır.")
        api_key = st.text_input("Gemini API anahtarı", type="password",
                               placeholder=".env kullanıyorsan boş bırak")
        consent = st.checkbox("Gemini'ye metin göndermeyi kabul ediyorum")
    else:
        st.caption("PDF, kaynak araması ve testler bilgisayarında işlenir. "
                   "Bu mod üretken yapay zekâ kullanmaz.")
    uploaded_pdf = st.file_uploader("PDF seç", type=["pdf"],
                                    help="Metin içeren PDF, en fazla 20 MB ve 150 sayfa.")
    if st.button("Dokümanı işle", type="primary", disabled=uploaded_pdf is None or (cloud and not consent)):
        with st.spinner("Sayfalar okunuyor…"):
            try:
                chunks = extract_pdf_chunks(uploaded_pdf.getvalue())
                index = build_index(chunks, use_gemini=cloud, api_key=api_key)
                reset_document(index, uploaded_pdf.name)
                st.success(f"{len(chunks)} kaynak parçası hazır.")
            except Exception as error:
                error_message("PDF işlenemedi", error)
    if st.button("Örnek notları dene", help="API anahtarı gerekmez"):
        reset_document(build_index(demo_chunks()), "Örnek biyoloji notları")
    if st.session_state.index is not None:
        if st.button("Çalışma alanını temizle"):
            reset_document()
            st.rerun()

index = st.session_state.index
if index is None:
    st.subheader("Bugün ne öğrenmek istiyorsun?")
    left, middle, right = st.columns(3)
    with left:
        st.markdown("### 💬 Kaynaklı arama")
        st.write("Bir soru sor ve notlarındaki ilgili sayfalara dön.")
    with middle:
        st.markdown("### 🎙️ Sesli çalışma")
        st.write("Seçilmiş bölümlerden dinlenebilir çalışma notları oluştur.")
    with right:
        st.markdown("### 📝 Kendini test et")
        st.write("Çoktan seçmeli soruları çöz ve açıklamalarını incele.")
    st.info("Sol taraftan bir PDF yükle veya ücretsiz örnek notları aç.")
    st.stop()

missing_cloud_consent = index["mode"] == "gemini" and (not cloud or not consent)
if missing_cloud_consent:
    st.warning("Bu belge Gemini ile indekslendi. Devam etmek için Gemini modunu ve onayı seç "
               "veya belgeyi yerel modda yeniden işle.")
doc_mode = "Gemini AI" if index["mode"] == "gemini" else "Yerel"
col1, col2, col3 = st.columns(3)
col1.metric("Kaynak", str(st.session_state.doc_name))
col2.metric("Metin içeren sayfa", len({c["page"] for c in index["chunks"]}))
col3.metric("Aktif mod", doc_mode)

qa_tab, podcast_tab, quiz_tab = st.tabs(["💬 Soru & kaynaklar", "🎙️ Sesli çalışma", "📝 Test"])
version = st.session_state.doc_version

with qa_tab:
    st.subheader("Notlarına sor")
    st.caption("Yerel mod ilgili alıntıları bulur; Gemini modu kaynaklara dayalı yanıt üretir.")
    with st.form(f"question_{version}"):
        question = st.text_input("Sorun", placeholder="Örneğin: Fotosentez nedir?", max_chars=500)
        ask_clicked = st.form_submit_button("Kaynaklarda ara", type="primary",
                                            disabled=missing_cloud_consent)
    if ask_clicked:
        if not question.strip():
            st.warning("Önce bir soru yaz.")
        else:
            with st.spinner("Kaynaklar aranıyor…"):
                try:
                    st.session_state.qa_result = ask_with_sources(index, question.strip(), api_key=api_key)
                    st.session_state.qa_question = question.strip()
                except Exception as error:
                    error_message("Yanıt oluşturulamadı", error)
    if st.session_state.qa_result is not None:
        result = st.session_state.qa_result
        st.markdown("### Sonuç")
        st.text(st.session_state.qa_question)
        # Untrusted document/model strings are rendered as text, never HTML/Markdown.
        st.text(result["answer"])
        if result["sources"]:
            st.markdown("### Kaynaklar")
            for source in result["sources"]:
                with st.expander(f"Sayfa {source['page']} · {source['id']}"):
                    st.text(source["text"])
            report = st.session_state.qa_question + "\n\n" + result["answer"] + "\n\n" + "\n\n".join(
                f"Sayfa {s['page']}: {s['text']}" for s in result["sources"])
            st.download_button("Soru ve kaynakları indir", report, "studycast-sources.txt",
                               mime="text/plain")

with podcast_tab:
    st.subheader("Dinlenebilir ders notu")
    sampled = sample_chunks(index)
    st.caption(f"Belge boyunca seçilen {len(sampled)} / {len(index['chunks'])} parçadan metin hazırlanır. "
               "Belgenin tamamını özetlediği garanti edilmez.")
    if st.button("Çalışma metni oluştur", type="primary", disabled=missing_cloud_consent):
        with st.spinner("Çalışma metni hazırlanıyor…"):
            try:
                st.session_state.podcast_text = generate_podcast_script(index, api_key=api_key)
                st.session_state.audio = None
            except Exception as error:
                error_message("Metin oluşturulamadı", error)
    if st.session_state.podcast_text:
        st.text(st.session_state.podcast_text)
        st.download_button("Metni indir", st.session_state.podcast_text, "studycast-notes.txt",
                           mime="text/plain")
        voice = st.selectbox("Türkçe ses", VOICES, format_func=lambda v: "Emel" if "Emel" in v else "Ahmet")
        st.caption("MP3 oluşturmak, seçili çalışma metnini Microsoft Edge-TTS hizmetine gönderir. "
                   "Yerel modda da bu işlem internet gerektirir.")
        if st.button("MP3 oluştur (çevrimiçi)", disabled=missing_cloud_consent):
            with st.spinner("Ses hazırlanıyor…"):
                try:
                    st.session_state.audio = text_to_mp3(st.session_state.podcast_text, voice)
                except Exception as error:
                    error_message("Ses oluşturulamadı", error)
        if st.session_state.audio:
            st.audio(st.session_state.audio, format="audio/mpeg")
            st.download_button("MP3 indir", st.session_state.audio, "studycast-notes.mp3",
                               mime="audio/mpeg")

with quiz_tab:
    st.subheader("Kendini test et")
    st.caption("Yerel mod kaynak cümlelerinden boşluk doldurma soruları üretir. "
               "Gemini modu çoktan seçmeli kavrama soruları hazırlar.")
    count = st.slider("Soru sayısı", 3, 10, 5)
    if st.button("Test üret", type="primary", disabled=missing_cloud_consent):
        with st.spinner("Sorular hazırlanıyor…"):
            try:
                items = generate_quiz(index, count, api_key=api_key)
                st.session_state.quiz_items = items
                st.session_state.quiz_version += 1
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = []
                if len(items) < count:
                    st.info(f"Notlardan {len(items)} geçerli soru oluşturulabildi.")
            except Exception as error:
                error_message("Test oluşturulamadı", error)
    items = st.session_state.quiz_items
    if items:
        qversion = st.session_state.quiz_version
        if not st.session_state.quiz_submitted:
            choices = []
            with st.form(f"quiz_{qversion}"):
                for i, item in enumerate(items, 1):
                    st.text(f"{i}. {item['question']}")
                    choice = st.radio(f"Cevap {i}", range(4), index=None,
                                      key=f"choice_{qversion}_{i}",
                                      format_func=lambda n, opts=item["options"]: opts[n])
                    choices.append(choice)
                submitted = st.form_submit_button("Cevapları kontrol et")
            if submitted:
                if any(choice is None for choice in choices):
                    st.warning("Tüm soruları yanıtla.")
                else:
                    st.session_state.quiz_answers = choices
                    st.session_state.quiz_submitted = True
                    st.rerun()
        else:
            choices = st.session_state.quiz_answers
            correct = sum(choice == item["answer"] for choice, item in zip(choices, items))
            st.metric("Sonuç", f"{correct} / {len(items)}")
            st.progress(correct / len(items))
            for i, (choice, item) in enumerate(zip(choices, items), 1):
                st.text(f"{i}. {item['question']}")
                st.text(f"Cevabın: {item['options'][choice]}")
                (st.success if choice == item["answer"] else st.warning)(
                    f"Doğru cevap: {item['options'][item['answer']]} · Sayfa {item['page']}")
                st.text(item["explanation"])
            if st.button("Tekrar çöz"):
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = []
                st.session_state.quiz_version += 1
                st.rerun()
