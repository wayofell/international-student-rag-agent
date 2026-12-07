from uuid import uuid4

import streamlit as st

from src.config import MAX_QUESTION, Settings
from src.rag.embeddings import E5Embeddings
from src.rag.store import Library
from src.services.chat import ask
from src.services.language import NAMES
from src.ui.library import knowledge_page, show_hit
from src.ui.strings import QUESTIONS, SAMPLE_QUESTIONS, label

st.set_page_config(
    page_title="AI Assistant for International Students",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="auto",
)
st.html("""
<style>
.stMainBlockContainer {max-width: 62rem; padding-top: 3.1rem; padding-bottom: 3rem;}
[data-testid="stSidebar"] {border-right: 1px solid #dce4dc;}
h1 {font-family: "Baskervville", Georgia, serif; font-weight: 500; line-height: 1.14;}
[data-testid="stChatMessage"] {background-color: #fff; border: 1px solid #e0e7e1; border-radius: .8rem;}
.st-key-suggestions button {text-align: left; justify-content: flex-start; min-height: 3.2rem;}
@media (max-width: 700px) {.stMainBlockContainer {padding-top: 1.5rem;}}
</style>
""")


@st.cache_resource
def encoder(home):
    return E5Embeddings(home)


def fresh_chat(chats, key):
    chat_id = uuid4().hex
    chats[chat_id] = []
    st.session_state[key] = chat_id


def render_answer(reply, t, lang):
    st.text(reply.text)
    if reply.notice:
        st.info(reply.notice)
    if reply.sources:
        st.markdown("**" + t("sources") + "**")
        for n, ref in enumerate(reply.sources, 1):
            show_hit(ref.hit, n, lang, ref.quotes)
    if reply.matches:
        st.markdown("**" + t("matches") + "**")
        for n, hit in enumerate(reply.matches, 1):
            show_hit(hit, n, lang)
    if reply.searches:
        with st.expander(t("trace")):
            for trace in reply.searches:
                if trace.keywords:
                    st.text(" · ".join(trace.keywords))
                st.text(f"{t(trace.category or 'all')} · {trace.query} · {len(trace.hits)}")


def main():
    state = st.session_state
    if state.get("ui_lang") not in NAMES:
        state.ui_lang = "en"
    current_lang = state.ui_lang
    with st.sidebar:
        st.markdown("**Inha Technical College**")
        lang = st.selectbox(
            label("language", current_lang),
            list(NAMES),
            key="ui_lang",
            format_func=NAMES.get,
            label_visibility="collapsed",
        )

        def t(key):
            return label(key, lang)

        page = st.radio(
            t("app"), ["chat", "kb"], format_func=t, label_visibility="collapsed", key="nav"
        )
        st.divider()
        corpus = st.selectbox(t("library"), ["official", "sample"], format_func=t, key="corpus")
        if corpus == "sample":
            st.caption(t("sample_note"))
    try:
        cfg = Settings.load()
        lib = Library(cfg, corpus, encoder(cfg.home))
        entries = lib.entries()
    except Exception:
        st.error(t("index_error"))
        return
    all_chats = state.setdefault("chat_store", {})
    chats = all_chats.setdefault(corpus, {})
    active_key = "active_" + corpus
    if not chats:
        fresh_chat(chats, active_key)
    with st.sidebar:
        st.caption(
            f"{t('docs')} · {len(entries)}     /     {t('chunks')} · {sum(e.chunks for e in entries)}"
        )
        if page == "chat":
            st.divider()
            st.button(
                t("new"),
                icon=":material/add:",
                width="stretch",
                key="new_chat",
                on_click=fresh_chat,
                args=(chats, active_key),
            )
            active = st.selectbox(
                t("history"),
                list(reversed(chats)),
                format_func=lambda k: chats[k][0][0][:45] if chats[k] else t("new"),
                key=active_key,
            )
            history = chats[active]
            st.button(
                t("clear"),
                key="clear_chat",
                type="tertiary",
                disabled=not history,
                on_click=history.clear,
            )
    if page == "kb":
        knowledge_page(lib, entries, lang)
        return
    st.caption(t("app"))
    selected = None
    if not history:
        st.title(t("hero"))
        st.write(t("intro"))
        with st.container(key="suggestions"):
            columns = st.columns(2)
            choices = SAMPLE_QUESTIONS if corpus == "sample" else QUESTIONS
            for n, question in enumerate(choices):
                prompt = question[list(NAMES).index(lang)]
                if columns[n % 2].button(prompt, width="stretch", key=f"suggest_{n}"):
                    selected = prompt
        if not entries:
            st.info(t("empty"))
    for user, reply in history:
        with st.chat_message("user"):
            st.text(user)
        with st.chat_message("assistant"):
            render_answer(reply, t, lang)
    prompt = st.chat_input(t("ask"), max_chars=MAX_QUESTION, key="question") or selected
    if prompt:
        with st.chat_message("user"):
            st.text(prompt)
        with st.spinner(t("working")):
            reply = ask(lib, prompt, history, lang)
        history.append((prompt, reply))
        st.rerun()


main()
