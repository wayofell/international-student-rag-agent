import pytest
from streamlit import cache_resource
from streamlit.testing.v1 import AppTest

from src.config import ROOT
from tests.conftest import TestVectors


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDENT_RAG_HOME", str(tmp_path))
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("RAG_MIN_SCORE", "-1")
    monkeypatch.setattr("src.rag.embeddings.E5Embeddings", lambda _: TestVectors())
    cache_resource.clear()
    test = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not test.exception
    yield test
    cache_resource.clear()


def button(app, label):
    return next(b for b in app.button if b.label == label)


def test_start_chat_switch_languages_and_clear(app):
    assert app.selectbox(key="ui_lang").value == "en"
    assert app.selectbox(key="ui_lang").options == ["English", "한국어"]
    assert app.title[0].value == "What would you like to know?"
    app.chat_input(key="question").set_value("어떤 규칙이 있나요?").run()
    assert "자료실에서" in " ".join(t.value for t in app.text)
    app.button(key="new_chat").click().run()
    assert len(app.chat_message) == 0
    app.selectbox(key="active_official").select_index(1).run()
    assert len(app.chat_message) == 2
    app.button(key="clear_chat").click().run()
    assert not app.chat_message
    for lang, title in [
        ("ko", "무엇이 궁금하신가요?"),
        ("en", "What would you like to know?"),
    ]:
        app.selectbox(key="ui_lang").set_value(lang).run()
        assert app.title[0].value == title
        assert not app.exception


def test_upload_refresh_search_offline_and_corpus_switch(app):
    app.radio(key="nav").set_value("kb").run()
    app.button(key="index_starters").click().run()
    assert app.metric[0].value == "9"
    assert "Residence hall rules" in app.dataframe[0].value["Document title"].tolist()
    app.file_uploader[0].upload("desk.txt", b"The desk in the classroom is green.", "text/plain")
    button(app, "Upload and index").click().run()
    assert app.metric[0].value == "10"
    app.button(key="index_starters").click().run()
    assert app.metric[0].value == "10"
    app.text_input[0].set_value("classroom desk")
    button(app, "Search passages").click().run()
    assert any("desk.txt" in e.label for e in app.expander)
    app.radio(key="nav").set_value("chat").run()
    app.button(key="suggest_0").click().run()
    assert any("OPENAI_API_KEY" in t.value for t in app.text)
    app.chat_input[0].set_value("What does TOPIK assess?").run()
    assert len(app.chat_message) == 4 and not app.exception
    app.selectbox(key="corpus").set_value("sample").run()
    assert not app.chat_message
    app.radio(key="nav").set_value("kb").run()
    app.button(key="index_starters").click().run()
    assert app.metric[0].value == "2"
    assert not app.exception
