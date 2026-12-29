# Database

- Use a local SQLite database, accessed through Python's `sqlite3`.
- Use parameterized queries and transactions for writes.
- Keep the database file out of version control.
- Store data in `data/podlite.db`, created on first use.
- Store missing optional metadata as NULL, not UI fallback values.
- Create missing tables on first use and preserve existing subscriptions.
- Enable foreign key enforcement on every connection before any transaction.
- Scope playback progress to the subscription and episode key. Use
  `ON DELETE CASCADE` to remove progress when a subscription is deleted.
- Store one current position per episode as finite, nonnegative seconds.
  Update it on subsequent saves and clear it on completion. A missing
  position means playback starts at the beginning.
