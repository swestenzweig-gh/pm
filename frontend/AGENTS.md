# Frontend

## What this is

The Kanban board UI, exported as static files and served by the FastAPI backend. Login is wired to the backend (Part 4); board state still lives in React memory and resets on page reload until Part 7 wires it to the API.

## Stack

- Next.js 16, React 19, TypeScript
- Tailwind CSS v4 (CSS-first config via `globals.css`, no `tailwind.config.*`)
- `@dnd-kit/core` + `@dnd-kit/sortable` for drag-and-drop
- Vitest + Testing Library for unit tests
- Playwright for E2E tests

## File structure

```
src/
  app/
    layout.tsx          root layout, loads Google Fonts (Space Grotesk display, Manrope body)
    page.tsx            auth guard: checks /api/me, redirects to /login or renders <KanbanBoard onLogout>
    login/page.tsx      login form; posts to /api/login and navigates to / on success
    globals.css         CSS variables for the color scheme + Tailwind import
  components/
    KanbanBoard.tsx     top-level stateful component; owns all board state and handlers
    KanbanColumn.tsx    renders one column; droppable target; contains card list + NewCardForm
    KanbanCard.tsx      individual draggable card with title, details, and a delete button
    KanbanCardPreview.tsx  static clone rendered by DragOverlay during a drag
    NewCardForm.tsx     inline add-card form (toggled open/closed per column)
  lib/
    kanban.ts           types (Card, Column, BoardData), initialData, moveCard, createId
    kanban.test.ts      unit tests for moveCard
    auth.ts             login, logout, isAuthenticated fetch helpers
  test/
    setup.ts            Vitest setup (extends jest-dom matchers)
    vitest.d.ts         type augmentation for jest-dom
tests/
  auth.spec.ts          E2E: redirect to login, bad credentials, login and logout
  kanban.spec.ts        E2E: board behavior (signs in first)
  helpers.ts            signIn helper shared by E2E specs
```

## Data model

```ts
type Card   = { id: string; title: string; details: string }
type Column = { id: string; title: string; cardIds: string[] }
type BoardData = { columns: Column[]; cards: Record<string, Card> }
```

Columns are an ordered array. Card order within a column is the `cardIds` array order. Cards are stored flat in a lookup map keyed by id.

## Color scheme (CSS variables)

| Variable             | Value     | Usage                        |
|----------------------|-----------|------------------------------|
| `--accent-yellow`    | `#ecad0a` | accent lines, drag highlights |
| `--primary-blue`     | `#209dd7` | links, key sections          |
| `--secondary-purple` | `#753991` | submit buttons               |
| `--navy-dark`        | `#032147` | main headings, body text     |
| `--gray-text`        | `#888888` | supporting text, labels      |
| `--surface`          | `#f7f8fb` | page background              |
| `--stroke`           | `rgba(3,33,71,0.08)` | borders        |

Always use these variables — never hardcode hex values.

## Fonts

- `--font-display` (Space Grotesk): headings, card titles — apply via `font-display` class
- `--font-body` (Manrope): all other text — default body font

## Key behaviors

- **Column rename**: the column title is an `<input>` that fires `onRename` on every keystroke (controlled, immediate)
- **Add card**: each column has a `NewCardForm` that toggles open; requires a non-empty title; details are optional
- **Delete card**: "Remove" button on each card; no confirmation dialog
- **Drag-and-drop**: dropping a card onto a column drops it at the end; dropping onto another card inserts before that card; same-column reordering supported

## Tests

Run unit tests: `npm run test:unit` (Vitest)
Run E2E tests: `npm run test:e2e` (Playwright against the Docker container on port 8000; run `./scripts/start.sh` first so it serves the current code)
Run all: `npm run test:all`

Unit tests use `jsdom` environment (configured in `vitest.config.ts`). `data-testid` attributes are present on columns (`column-{id}`) and cards (`card-{id}`) for test targeting.

## Notes for agents

- `next.config.ts` sets `trailingSlash: true` so `/login` exports as `login/index.html`; FastAPI's `StaticFiles` does not map `/login` to `login.html`.
- Next.js renders a hidden `role="alert"` route announcer, so E2E tests should not select by `getByRole("alert")` alone.
- When switching to static export (Part 3), set `output: 'export'` in `next.config.ts`. This disables API routes and server components — keep everything client-side (`"use client"`).
- The `initialData` in `kanban.ts` is replaced by a real API call in Part 7; do not remove it before then.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
