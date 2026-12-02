
import streamlit as st
import requests
import re
import unicodedata

from bs4 import BeautifulSoup
from urllib.parse import urlparse, unquote

st.set_page_config(
    page_title="Short Story to TXT",
    layout="wide"
)

API_URL = "https://en.wikisource.org/w/api.php"

HEADERS = {
    "User-Agent": (
        "AntConcTeachingTool/1.0 "
        "(University teaching application; "
        "contact: YOUR_EMAIL_ADDRESS)"
    )
}


@st.cache_data(ttl=86400, show_spinner=False)
def extract_story(url):

    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or parsed.hostname != "en.wikisource.org"
        or not parsed.path.startswith("/wiki/")
    ):
        raise ValueError(
            "Please enter an English Wikisource URL."
        )

    # Extract the page identifier from the URL
    page = unquote(
        parsed.path.removeprefix("/wiki/")
    )

    # Retrieve rendered HTML through the official API
    params = {
        "action": "parse",
        "page": page,
        "prop": "text",
        "format": "json",
        "formatversion": 2,
        "redirects": 1
    }

    response = requests.get(
        API_URL,
        params=params,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if "error" in data:
        raise ValueError(data["error"]["info"])

    html = data["parse"]["text"]
    title = data["parse"]["title"].split("/")[-1]

    soup = BeautifulSoup(html, "html.parser")

    # Remove navigation, metadata, page numbers,
    # footnotes and editorial elements
    selectors = [
        ".ws-header",
        "#headerContainer",
        ".headerContainer",
        ".ws-footer",
        ".pagenum",
        ".pagenumber",
        ".mw-editsection",
        ".reference",
        ".references",
        ".licenseContainer",
        ".sistersitebox",
        ".navbox",
        ".noprint",
        ".toc",
        "table",
        "script",
        "style"
    ]

    for element in soup.select(", ".join(selectors)):
        element.decompose()

    # Preserve explicit line breaks
    for br in soup.find_all("br"):
        br.replace_with("\n")

    # Extract literary paragraphs
    paragraphs = []

    for element in soup.find_all(["p", "blockquote"]):

        if element.find_parent(["p", "blockquote"]):
            continue

        text = element.get_text().strip()

        if text:
            paragraphs.append(text)

    text = "\n\n".join(paragraphs)

    # Normalize Unicode and whitespace
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\xa0", " ")
    text = text.replace("\u200b", "")
    text = re.sub(r"[ \t]+", " ", text)

    if not text.strip():
        raise ValueError("No literary text was found.")

    return title, text.strip()


# Application interface

st.title("Short Story to TXT")

st.markdown("""
Download a literary text for analysis in **AntConc**.

1. Find a story on [Wikisource](https://en.wikisource.org/wiki/Category:Short_stories).
2. Open the individual story.
3. Copy and paste its URL below.
4. Extract and download the text.
""")

url = st.text_input(
    "Wikisource URL",
    placeholder="https://en.wikisource.org/wiki/..."
)

if st.button("Extract story", type="primary"):

    st.session_state.pop("story", None)
    st.session_state.pop("title", None)

    try:
        with st.spinner("Extracting story..."):

            title, text = extract_story(url.strip())

            st.session_state["title"] = title
            st.session_state["story"] = text

    except Exception as e:
        st.error(f"Could not extract the story: {e}")


if "story" in st.session_state:

    title = st.text_input(
        "Story title",
        key="title"
    )

    text = st.text_area(
        "Text preview",
        key="story",
        height=500
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Words", len(text.split()))
    col2.metric("Characters", len(text))
    col3.metric(
        "Paragraphs",
        len(text.split("\n\n"))
    )

    filename = re.sub(r"[^\w\s-]", "", title)
    filename = re.sub(r"\s+", "_", filename.strip())
    filename = filename.lower() or "short_story"

    st.download_button(
        "Download TXT file",
        data=text.encode("utf-8"),
        file_name=filename + ".txt",
        mime="text/plain; charset=utf-8",
        type="primary"
    )

    st.caption("UTF-8 encoded · AntConc compatible")
