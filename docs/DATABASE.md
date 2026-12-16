# Database

SQLite, one file, created automatically on startup if it doesn't exist. The machine-readable definition is in [schema.json](schema.json).

## Tables

```mermaid
erDiagram
    users ||--o| boards : owns
    boards ||--|{ columns : has
    columns ||--o{ cards : holds
```

| Table     | Purpose | Key points |
|-----------|---------|------------|
| `users`   | One row per account | `username` is unique. No password column: the MVP checks hardcoded credentials (`user` / `password`) in code. |
| `boards`  | A user's Kanban board | `UNIQUE(user_id)` enforces one board per user. Dropping that constraint is all it takes to allow several later. |
| `columns` | The board's columns | `position` gives left-to-right order. Fixed at 5 per board: seeded once, then only renamed. |
| `cards`   | Cards in a column | `position` gives top-to-bottom order within the column. `details` is optional (empty string). |

Every foreign key uses `ON DELETE CASCADE`, so deleting a user removes their board, columns and cards.

```sql
CREATE TABLE IF NOT EXISTS users (
    id       INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS boards (
    id      INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS columns (
    id       INTEGER PRIMARY KEY,
    board_id INTEGER NOT NULL REFERENCES boards(id) ON DELETE CASCADE,
    title    TEXT NOT NULL,
    position INTEGER NOT NULL,
    UNIQUE (board_id, position)
);

CREATE TABLE IF NOT EXISTS cards (
    id        INTEGER PRIMARY KEY,
    column_id INTEGER NOT NULL REFERENCES columns(id) ON DELETE CASCADE,
    title     TEXT NOT NULL,
    details   TEXT NOT NULL DEFAULT '',
    position  INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS cards_column_position ON cards (column_id, position);
```

## Ordering

Positions are 0-based integers, kept contiguous (0, 1, 2, ...) within each column.

- **Read**: `ORDER BY columns.position, cards.position`.
- **Add**: new card goes at the end (`position` = current card count).
- **Delete**: shift later cards in that column up by one.
- **Move** (to column C at position P):
  1. Shift cards after the old position in the old column up by one.
  2. Shift cards at or after P in column C down by one.
  3. Set the card's `column_id = C, position = P`.

Every write (add, delete, move, rename) runs in a single `BEGIN IMMEDIATE ... COMMIT` transaction, including the reads it depends on (such as the card count for an add). `IMMEDIATE` takes SQLite's write lock up front, so concurrent writes run one after another and none of them sees positions another is changing. Without it, two adds to the same column could read the same count and get the same position.

`cards.position` is not `UNIQUE` because SQLite checks uniqueness row by row and can't defer it, so step 2 would fail partway through. The transactions keep positions consistent instead. Boards are small, so shifting rows costs nothing noticeable.

## IDs

Integer primary keys. The API returns them as-is; the frontend (Part 7) uses them as React keys and drag-and-drop ids in place of today's `col-backlog` / `card-1` strings.

## Seed data

On first successful login, if the user has no board, the backend creates the `users` row (if missing), a board, the 5 columns (Backlog, Discovery, In Progress, Review, Done) and the 8 sample cards from the current frontend demo data, in one transaction.

## Connection settings

- `PRAGMA foreign_keys = ON` on every connection. SQLite defaults it to off, which would silently skip cascades.
- One connection per request, opened in autocommit mode (`isolation_level=None`) so the backend issues `BEGIN IMMEDIATE` itself. Python's default mode would only start a transaction at the first write, leaving earlier reads outside it.
- A writer that finds the lock taken waits up to Python's default 5-second `timeout` rather than failing immediately.
- The DB file lives at `/app/data/pm.db` in the container, on a Docker volume so data survives container rebuilds (wired up in Part 6/7).

## Migrations

No migration tool. The schema version is stored in SQLite's built-in `PRAGMA user_version` (currently `1`).

- On startup, the backend runs the `CREATE ... IF NOT EXISTS` statements above, then sets `user_version` to 1 on a new database.
- A future schema change adds a numbered step (for example "if `user_version` < 2: `ALTER TABLE ...`; set `user_version` = 2") that runs once on existing databases.
- Until real data matters, deleting the DB file is also fine: it is recreated and reseeded on next login.
