# Architecture

PodLite is a local podcast application without login.

## Technology Stack

- Python for application logic.
- Streamlit for the web interface.
- JavaScript for browser playback events.
- SQLite for local persistence.
- Python standard library for fetching and parsing RSS feeds.
- pytest for Python tests and Node.js for player tests.

## Structure

- `app.py`: Streamlit pages and navigation using session state.
- `assets/player.js`: browser audio controls and playback events.
- `podlite/service.py`: application logic.
- `podlite/feeds.py`: RSS, podcast metadata, and episode metadata.
- `podlite/database.py`: SQLite persistence.

The UI accesses persistence through services.

## Episode Playback

Stream audio directly from RSS URLs and save playback progress in SQLite.

Starting with v5, PodLite replaces `st.audio` with a custom Streamlit V2
player because `st.audio` cannot report the current playback position to
Python. Each player runs in its own `@st.fragment` so saving progress
does not reload the feed.
