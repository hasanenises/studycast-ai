import json
from io import BytesIO
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from pypdf import PdfWriter
from app.rag import (ask_with_sources, build_index, demo_chunks, extract_pdf_chunks,
                     generate_podcast_script, generate_quiz, retrieve_relevant_chunks,
                     sample_chunks, tokenize, validate_quiz)
from app.tts import text_to_mp3


class MockModels:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def embed_content(self, **kwargs):
        self.calls.append(kwargs)
        contents = kwargs["contents"]
        return SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0, 2.0]) for _ in contents])

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text=json.dumps(self.response))


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.index = build_index(demo_chunks())

    def test_no_key_needed(self):
        with patch("app.rag._get_client", side_effect=AssertionError("unexpected cloud call")):
            self.assertEqual(build_index(demo_chunks())["mode"], "local")

    def test_turkish_tokens(self):
        self.assertIn("ışık", tokenize("IŞIK ile"))
        self.assertNotIn("ile", tokenize("IŞIK ile"))

    def test_retrieval(self):
        result = retrieve_relevant_chunks(self.index, "klorofil")
        self.assertEqual(result[0]["page"], 1)

    def test_no_match_refuses(self):
        result = ask_with_sources(self.index, "astronomi kuasar")
        self.assertEqual(result["sources"], [])
        self.assertIn("bulamadım", result["answer"])

    def test_ask_includes_excerpt(self):
        result = ask_with_sources(self.index, "mitokondri")
        self.assertIn("Sayfa 2", result["answer"])
        self.assertEqual(result["sources"][0]["page"], 2)

    def test_blank_question(self):
        with self.assertRaises(ValueError):
            ask_with_sources(self.index, "")

    def test_sampling_includes_end(self):
        chunks = [{"page": i + 1, "text": f"Text {i}", "id": str(i)} for i in range(30)]
        sample = sample_chunks(build_index(chunks), 4)
        self.assertEqual([c["page"] for c in sample], [1, 11, 20, 30])

    def test_local_script_has_multiple_pages(self):
        result = generate_podcast_script(self.index)
        self.assertIn("Sayfa 1", result)
        self.assertIn("Sayfa 3", result)

    def test_local_quiz(self):
        quiz = generate_quiz(self.index, 5)
        self.assertEqual(len(quiz), 5)
        for question in quiz:
            self.assertEqual(len(set(question["options"])), 4)
            self.assertGreaterEqual(question["answer"], 0)
            self.assertIn("_____", question["question"])
            self.assertIn(question["options"][question["answer"]], question["explanation"])

    def test_invalid_quiz_response(self):
        with self.assertRaises(ValueError):
            validate_quiz([{"question": "test", "options": ["A", "A", "B", "C"],
                            "answer": 0, "page": 1, "explanation": "test"}], {1}, 5)

    def test_invalid_quiz_page(self):
        with self.assertRaises(ValueError):
            validate_quiz([{"question": "test", "options": ["A", "D", "B", "C"],
                            "answer": 0, "page": 99, "explanation": "test"}], {1}, 5)

    def test_pdf_blank(self):
        writer = PdfWriter()
        writer.add_blank_page(100, 100)
        output = BytesIO()
        writer.write(output)
        self.assertEqual(extract_pdf_chunks(output.getvalue()), [])
        with self.assertRaises(ValueError):
            build_index([])

    def test_pdf_page_extraction(self):
        # Produce a tiny valid PDF with a standard Helvetica font and actual text streams.
        writer = PdfWriter()
        from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        for text in ("First page explains plants.", "Second page explains animals."):
            page = writer.add_blank_page(300, 300)
            font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                     NameObject("/Subtype"): NameObject("/Type1"),
                                     NameObject("/BaseFont"): NameObject("/Helvetica")})
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
            content = DecodedStreamObject()
            content.set_data(f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode())
            page[NameObject("/Contents")] = writer._add_object(content)
        output = BytesIO()
        writer.write(output)
        chunks = extract_pdf_chunks(output.getvalue())
        self.assertEqual([c["page"] for c in chunks], [1, 2])
        self.assertIn("animals", chunks[1]["text"])

    def test_invalid_overlap_raises(self):
        with self.assertRaises(ValueError):
            extract_pdf_chunks(b"not a pdf", chunk_size=5, overlap=5)

    def test_gemini_mock_validated_citations(self):
        models = MockModels({"answer": "Kaynakta klorofil var.", "pages": [1], "supported": True})
        client = SimpleNamespace(models=models)
        index = build_index(demo_chunks(), use_gemini=True, client=client)
        result = ask_with_sources(index, "klorofil", client=client)
        self.assertEqual(result["answer"], "Kaynakta klorofil var.")
        self.assertTrue(all(c["page"] == 1 for c in result["sources"]))
        self.assertEqual(models.calls[0]["config"]["task_type"], "RETRIEVAL_DOCUMENT")
        self.assertEqual(models.calls[1]["config"]["task_type"], "RETRIEVAL_QUERY")

    def test_gemini_mock_rejects_invented_page(self):
        client = SimpleNamespace(models=MockModels({"answer": "Fake page.", "pages": [999],
                                                   "supported": True}))
        index = build_index(demo_chunks(), use_gemini=True, client=client)
        result = ask_with_sources(index, "klorofil", client=client)
        self.assertFalse(result["sources"])

    def test_tts_no_files(self):
        async def fake(text, voice):
            self.assertEqual(text, "Hello world")
            return b"mp3"
        with patch("app.tts._synthesize_async", fake):
            self.assertEqual(text_to_mp3("# Hello world"), b"mp3")
        with self.assertRaises(ValueError):
            text_to_mp3("")


if __name__ == "__main__":
    unittest.main()
