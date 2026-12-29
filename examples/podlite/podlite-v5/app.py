"""Run with: python -m streamlit run app.py."""

from collections import Counter
from pathlib import Path

import streamlit as st

from podlite import service

ASSETS = Path(__file__).resolve().parent / "assets"
DEFAULT_COVER = ASSETS / "default-cover.svg"

st.set_page_config(page_title="PodLite", layout="centered")
st.title("PodLite")


@st.cache_data(ttl=3600, show_spinner=False)
def load_cover(url):
    return service.get_cover(url)


def show_cover(url, fallback_url=None):
    for candidate in dict.fromkeys((url, fallback_url)):
        cover = load_cover(candidate)
        if cover:
            try:
                st.image(cover, width=144)
                return
            except Exception:
                # Invalid image data should use the next available cover.
                continue
    st.image(str(DEFAULT_COVER), width=144)


def show_home():
    with st.form("subscribe"):
        url = st.text_input("RSS feed URL")
        submitted = st.form_submit_button("Subscribe")
    if submitted:
        try:
            with st.spinner("Subscribing..."):
                podcast = service.subscribe(url)
            st.success(f'Subscribed to {podcast["title"]}.')
        except service.SubscriptionError as exc:
            st.error(str(exc))

    st.header("My Podcasts")
    try:
        subscriptions = service.list_subscriptions()
    except service.SubscriptionError as exc:
        st.error(str(exc))
        return
    if st.session_state.get("pending_unsubscribe") not in {
        podcast["id"] for podcast in subscriptions
    }:
        st.session_state.pop("pending_unsubscribe", None)
    if not subscriptions:
        st.info("Add a podcast using its RSS feed URL to get started.")
    for podcast in subscriptions:
        with st.container(border=True):
            show_cover(podcast["cover_url"])
            st.subheader(podcast["title"])
            st.text(podcast["description"] or "No description available")
            episodes_action, unsubscribe_action = st.columns(2)
            if episodes_action.button("See Episodes", key=f'episodes_{podcast["id"]}'):
                st.session_state.selected_podcast = podcast
                st.rerun()
            if unsubscribe_action.button("Unsubscribe", key=f'unsubscribe_{podcast["id"]}'):
                st.session_state.pending_unsubscribe = podcast["id"]
                st.rerun()
            if st.session_state.get("pending_unsubscribe") == podcast["id"]:
                st.write(f'Unsubscribe from {podcast["title"]}?')
                confirm_action, cancel_action = st.columns(2)
                if confirm_action.button("Confirm", key=f'confirm_{podcast["id"]}'):
                    try:
                        service.unsubscribe(podcast["id"])
                    except service.SubscriptionError as exc:
                        st.error(str(exc))
                    else:
                        del st.session_state.pending_unsubscribe
                        st.rerun()
                if cancel_action.button("Cancel", key=f'cancel_{podcast["id"]}'):
                    del st.session_state.pending_unsubscribe
                    st.rerun()


audio_player = st.components.v2.component(
    "podlite_player",
    html='<audio controls preload="metadata" style="width:100%"></audio>',
    js=(ASSETS / "player.js").read_text(),
)


@st.fragment
def show_player(podcast_id, episode, occurrence):
    episode_key = episode["episode_key"]
    error = None
    try:
        start = service.load_progress(podcast_id, episode_key)
    except service.ProgressError as exc:
        start = 0
        error = str(exc)

    result = audio_player(
        key=f"player_{podcast_id}_{occurrence}_{episode_key}",
        data={"url": episode["audio_url"], "start": start},
        on_progress_change=lambda: None,
    )
    event = result.progress
    if isinstance(event, dict):
        try:
            if event.get("ended") is True:
                service.clear_progress(podcast_id, episode_key)
            else:
                service.save_progress(podcast_id, episode_key, event.get("seconds"))
        except service.ProgressError as exc:
            error = str(exc)
    if error:
        st.error(error)


def show_episodes():
    if st.button("Back to Podcasts"):
        del st.session_state.selected_podcast
        st.rerun()
    podcast = st.session_state.selected_podcast
    st.header(podcast["title"])
    st.button("Reload Episodes")
    st.caption("Up to 20 episodes in feed order")
    try:
        with st.spinner("Loading episodes..."):
            episodes = service.list_episodes(podcast["id"])
    except service.SubscriptionError as exc:
        st.error(str(exc))
        return
    if not episodes:
        st.info("No episodes available")
    occurrences = Counter()
    for episode in episodes:
        with st.container(border=True):
            show_cover(episode["cover_url"], podcast["cover_url"])
            st.subheader(episode["title"])
            st.caption(episode["date"] or "Date unavailable")
            st.text(episode["description"] or "No description available")
            if episode["audio_url"]:
                # Some feeds list the same episode more than once.
                key = episode["episode_key"]
                occurrences[key] += 1
                show_player(podcast["id"], episode, occurrences[key])
            else:
                st.caption("Audio unavailable")


if "selected_podcast" in st.session_state:
    show_episodes()
else:
    show_home()
