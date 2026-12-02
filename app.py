
import streamlit as st
import requests
import trafilatura
import re
from urllib.parse import urlparse
from bs4 import BeautifulSoup

st.set_page_config(
    page_title="Short Story to TXT",
    layout="centered"
)


def extract_story(url):

    # Validate the URL
    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or parsed.hostname not in [
            "americanliterature.com",
            "www.americanliterature.com"
        ]
    ):
        raise ValueError(
            "Please enter a valid American Literature URL."
        )

    # Retrieve the selected page
    response = requests.get(
        url,
        timeout=30,
        allow_redirects=False
    )
    response.raise_for_status()

    if response.is_redirect:
        raise ValueError("Please enter the final story URL.")

    html = response.text

    # Extract the story title
    soup = BeautifulSoup(html, "html.parser")
    heading = soup.find("h1")

    title = (
        heading.get_text(" ", strip=True)
        if heading else "Short story"
    )

    # Extract the primary textual content
    text = trafilatura.extract(
        html,
        include_comments=False,
        include_tables=False,
        include_links=False,
        include_images=False,
        favor_recall=True
    )

    if not text:
        raise ValueError(
            "No story text could be extracted."
        )

    # Normalize whitespace
    text = text.replace("\xa0", " ").strip()

    return title, text


def create_filename(title):

    filename = re.sub(r"[^\w\s-]", "", title)
    filename = re.sub(r"\s+", "_", filename)

    return filename.lower() + ".txt"


# Student interface

st.title("Short Story to TXT")

st.markdown("""
Convert a short story into a plain-text file
for analysis in **AntConc**.

1. Find a short story on American Literature.
2. Copy the address of the story.
3. Paste the address below.
4. Extract and download the text.
""")

url = st.text_input(
    "Short story URL",
    placeholder="https://americanliterature.com/..."
)

if st.button("Extract story", type="primary"):

    st.session_state.pop("story", None)
    st.session_state.pop("title", None)

    if not url.strip():
        st.warning("Please enter a URL.")

    else:
        try:
            with st.spinner("Extracting story..."):

                title, text = extract_story(url.strip())

                st.session_state["title"] = title
                st.session_state["story"] = text

        except Exception as e:
            st.error(f"Could not extract the story: {e}")


# Display the extracted story

if "story" in st.session_state:

    st.success("Text extracted successfully.")

    title = st.text_input(
        "Story title",
        key="title"
    )

    text = st.text_area(
        "Preview and edit the story",
        key="story",
        height=450
    )

    col1, col2 = st.columns(2)

    col1.metric("Words", len(text.split()))
    col2.metric("Characters", len(text))

    st.download_button(
        label="Download TXT file",
        data=text.encode("utf-8"),
        file_name=create_filename(title),
        mime="text/plain; charset=utf-8",
        type="primary"
    )

    st.caption(
        "The downloaded file can be opened "
        "directly in AntConc using UTF-8 encoding."
    )
