export default function ({ parentElement, data, setTriggerValue }) {
  const audio = parentElement.querySelector("audio");
  // A fragment rerun must not reload the media or reset the playback clock.
  if (audio.getAttribute("src") === data.url) return;

  let restoring = false;
  let lastSave = 0;
  function save() {
    lastSave = performance.now();
    setTriggerValue("progress", { seconds: audio.currentTime });
  }

  audio.onloadedmetadata = () => {
    const start = data.start;
    if (!(start > 0 && start < audio.duration)) return;
    for (let i = 0; i < audio.seekable.length; i++) {
      if (audio.seekable.start(i) <= start && start <= audio.seekable.end(i)) {
        restoring = true;
        try {
          audio.currentTime = start;
        } catch {
          // A remote stream may stop accepting seeks after metadata loads.
          restoring = false;
        }
        break;
      }
    }
  };
  audio.onplay = () => { lastSave = performance.now(); };
  audio.ontimeupdate = () => {
    if (!audio.paused && !audio.seeking && !audio.ended && !restoring &&
        performance.now() - lastSave >= 10000) save();
  };
  audio.onseeked = () => {
    if (!restoring && !audio.ended) save();
    restoring = false;
  };
  audio.onpause = () => {
    if (!audio.ended && !audio.seeking && !restoring && !audio.error) save();
  };
  audio.onended = () => setTriggerValue("progress", { ended: true });
  audio.src = data.url;
}
