# Story 5: Design

- `podlite/feeds.py`: identify each playable episode by its trimmed RSS
  GUID or, if blank or missing, its audio URL. Prefix keys with `guid:`
  or `url:` and scope them to the subscription.
- `app.py`: replace `st.audio` with a Streamlit V2 component in a separate
  `@st.fragment` per player. Use a stable key per subscription and episode.
  Keep RSS retrieval outside the fragment.
- Use native HTML audio controls and stream directly from the RSS URL.
  Apply the initial position once when metadata is available. Preserve
  the audio element across fragment reruns and ignore restoration events.
- Send progress and completion to Python via `setTriggerValue`. Give
  `ended` precedence over the pause generated at the end of playback.
- `podlite/service.py`: load, save and clear progress through
  `podlite/database.py`. Accept only finite, nonnegative positions.
  Translate storage failures into errors the episode card can display.
- Use SQLite alone for persistence. No new production dependencies.
