# Story 5: Tables

## playback_progress

Create the table on first use for both new and existing databases.
Preserve existing subscriptions.

| Column | Type | Constraints |
| --- | --- | --- |
| subscription_id | INTEGER | NOT NULL, references subscriptions(id) ON DELETE CASCADE |
| episode_key | TEXT | NOT NULL |
| position_seconds | REAL | NOT NULL, CHECK (position_seconds >= 0) |

- Use (subscription_id, episode_key) as the primary key.
- Enable SQLite foreign key enforcement on every connection before
  starting a transaction.
- Insert or update the position on save. Delete the row on completion.
  A missing row means playback starts at zero.
