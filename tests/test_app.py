from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


class ApplicationTests(unittest.TestCase):
    def test_offline_demo_entrypoint(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app" / "main.py"))
        app.run()
        self.assertFalse(app.exception)
        next(b for b in app.button if b.label == "Örnek notları dene").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any(m.value == "Yerel" for m in app.metric))
        next(t for t in app.text_input if t.label == "Sorun").set_value("klorofil")
        next(b for b in app.button if b.label == "Kaynaklarda ara").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("klorofil" in t.value.lower() for t in app.text))
        next(b for b in app.button if b.label == "Çalışma metni oluştur").click().run()
        self.assertFalse(app.exception)
        next(b for b in app.button if b.label == "Test üret").click().run()
        self.assertFalse(app.exception)
        quiz = [r for r in app.radio if r.label.startswith("Cevap ")]
        self.assertEqual(len(quiz), 5)
        items = app.session_state["quiz_items"]
        for radio, item in zip(quiz, items):
            radio.set_value(item["answer"])
        next(b for b in app.button if b.label == "Cevapları kontrol et").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any(m.value == "5 / 5" for m in app.metric))
        next(b for b in app.button if b.label == "Çalışma alanını temizle").click().run()
        self.assertFalse(app.exception)
        self.assertIsNone(app.session_state["index"])


if __name__ == "__main__":
    unittest.main()
