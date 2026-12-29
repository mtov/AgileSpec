# Story 5: Resume Playback

As a listener, I want to resume an episode from my saved position.

## Normal Case

- Start a new episode at the beginning when the listener presses Play.
- Save the position every 10 seconds during playback, on pause and
  after seeking forward or backward, including while paused.
- Reopen an episode after leaving the page, refreshing the browser or
  restarting PodLite. Show the last saved position and wait for Play.
- Keep progress independent across episodes and subscriptions.
- Save progress without interrupting playback or resetting other players.

## Edge Cases

- After an abrupt exit, resume from the last successful save.
- When playback ends, clear progress so the next play starts at zero.
- Confirming unsubscribe clears that podcast's progress. Cancelling
  preserves it. A new subscription starts without saved positions.
- If the saved position is outside the episode or seeking is unavailable,
  allow playback from the beginning.
- If reading progress fails, start at zero. If saving or clearing fails,
  keep the player usable. Report the failure in the affected card.
