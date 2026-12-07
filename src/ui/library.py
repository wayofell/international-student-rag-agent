import streamlit as st

from src.config import CATEGORIES
from src.rag.documents import Source
from src.rag.ingestion import ingest_starters, refresh
from src.services.language import tr
from src.ui.strings import label


def display_title(source, lang):
    return source.english_title if lang == "en" and source.english_title else source.title


def show_hit(hit, number, lang, quotes=()):
    s = hit.source
    suffix = f" · {label('page', lang)} {hit.page}" if hit.page is not None else ""
    # Expander text is Markdown. Escape link and image delimiters in uploaded titles.
    title = display_title(s, lang)
    name = title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    with st.expander(f"[{number}] {name}{suffix}"):
        if title != s.title:
            st.text("Original title · " + s.title)
        st.caption(
            f"{label(s.kind, lang)} · {label(s.category, lang)} · {label('score', lang)} {hit.score:.3f}"
        )
        if quotes:
            st.markdown("**" + label("quote", lang) + "**")
            for quote in quotes:
                st.text(quote)
        st.markdown("**" + label("excerpt", lang) + "**")
        st.text(hit.text)
        st.caption(
            f"{tr('published', lang)} · {s.published or tr('unknown', lang)}   /   "
            f"{tr('reviewed', lang)} · {s.reviewed or tr('unknown', lang)}   /   "
            f"{tr('indexed', lang)} · {hit.indexed[:10]}"
        )
        if s.url:
            url = s.url
            if hit.page is not None and s.filename.lower().endswith(".pdf"):
                url = url.split("#", 1)[0] + f"#page={hit.page}"
            st.link_button(label("open", lang), url)


def knowledge_page(lib, entries, lang):
    def t(key):
        return label(key, lang)

    st.title(t("kb"))
    if flash := st.session_state.pop("kb_flash", None):
        st.success(t(flash))
    cols = st.columns(3)
    cols[0].metric(t("docs"), len(entries))
    cols[1].metric(t("chunks"), sum(e.chunks for e in entries))
    cols[2].metric(t("topics"), len({e.source.category for e in entries}))
    if not entries:
        st.info(t("empty"))
    if st.button(
        t("refresh" if entries else "index"), key="index_starters", icon=":material/sync:"
    ):
        try:
            with st.spinner(t("working")):
                if entries:
                    refresh(lib)
                else:
                    ingest_starters(lib)
        except Exception:
            st.error(t("index_error"))
        else:
            st.session_state.kb_flash = "saved"
            st.rerun()
    st.divider()
    st.subheader(t("catalog"))
    category = st.selectbox(
        t("category"), ["all", *CATEGORIES], format_func=t, key="filter_" + lib.corpus
    )
    rows = [
        {
            t("title"): display_title(e.source, lang),
            t("category"): t(e.source.category),
            t("chunks"): e.chunks,
            tr("indexed", lang): e.indexed[:10],
        }
        for e in entries
        if category in ("all", e.source.category)
    ]
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch")
    elif entries:
        st.caption(t("none"))
    with st.form("lookup_" + lib.corpus):
        query = st.text_input(t("search"), max_chars=500)
        submitted = st.form_submit_button(t("search"), disabled=not entries)
    if submitted and query.strip():
        try:
            with st.spinner(t("working")):
                matches = lib.search(query, None if category == "all" else category)
            if not matches:
                st.info(t("none"))
            for n, hit in enumerate(matches, 1):
                show_hit(hit, n, lang)
        except Exception:
            st.error(t("index_error"))
    st.divider()
    st.subheader(t("upload"))
    st.caption(t("upload_note") if lib.corpus == "official" else t("sample_note"))
    with st.form("upload_" + lib.corpus, clear_on_submit=False):
        file = st.file_uploader(t("file"), type=["pdf", "md", "txt"], max_upload_size=10)
        title = st.text_input(t("title"), max_chars=180)
        topic = st.selectbox(t("category"), CATEGORIES, format_func=t)
        url = st.text_input(t("url"), max_chars=2048) if lib.corpus == "official" else ""
        left, right = st.columns(2)
        published = left.date_input(t("date"), value=None)
        reviewed = right.date_input(t("review_date"), value=None)
        upload = st.form_submit_button(t("submit"), type="primary")
    if upload:
        if file is None:
            st.warning(t("missing"))
            return
        try:
            kind = "SAMPLE DATA" if lib.corpus == "sample" else "manual upload"
            source = Source(
                filename=file.name,
                title=title or file.name,
                category=topic,
                url=url,
                published=published,
                reviewed=reviewed,
                kind=kind,
            )
            with st.spinner(t("working")):
                result = lib.index(source, file.getvalue())
        except ValueError:
            st.error(t("bad_file"))
        except Exception:
            st.error(t("index_error"))
        else:
            st.session_state.kb_flash = (
                "duplicate" if result.status in {"duplicate", "unchanged"} else "saved"
            )
            st.rerun()
