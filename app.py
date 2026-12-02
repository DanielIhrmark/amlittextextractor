
import streamlit as st
import re
import unicodedata

st.set_page_config(
    page_title="Short Story to TXT",
    layout="wide"
)

st.title("Short Story to TXT")

st.markdown("""
Convert a short story into a UTF-8 text file
for analysis in AntConc.

1. Open your chosen short story in your browser.
2. Copy the story or the entire page.
3. Paste the content below.
4. Clean and preview the text.
5. Download the TXT file.
""")

title = st.text_input("Story title")

raw_text = st.text_area(
    "Paste the copied text here",
    height=300
)

def clean_text(text):

    # Normalize Unicode characters
    text = unicodedata.normalize("NFC", text)

    # Replace non-breaking spaces
    text = text.replace("\xa0", " ")

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove invisible characters
    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    # Remove excessive horizontal whitespace
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


if st.button("Prepare text", type="primary"):
    st.session_state["cleaned_text"] = clean_text(raw_text)

if "cleaned_text" in st.session_state:

    st.subheader("Preview and edit")

    text = st.text_area(
        "Remove any remaining unwanted content",
        key="cleaned_text",
        height=500
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Words", len(text.split()))
    col2.metric("Characters", len(text))
    col3.metric("Lines", len(text.splitlines()))

    filename = re.sub(r"[^\w\s-]", "", title)
    filename = re.sub(r"\s+", "_", filename.strip())
    filename = filename.lower() or "short_story"

    st.download_button(
        "Download UTF-8 TXT",
        data=text.encode("utf-8"),
        file_name=filename + ".txt",
        mime="text/plain; charset=utf-8",
        type="primary"
    )
