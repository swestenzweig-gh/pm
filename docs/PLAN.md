# Project Plan

## Part 1: Plan

### Tasks
- [x] Review AGENTS.md and PLAN.md
- [x] Ask clarifying questions and get answers
- [x] Create `frontend/AGENTS.md` describing the existing frontend code
- [x] Enrich this document with detailed sub-tasks and success criteria for all parts
- [x] User approves plan

### Success criteria
- User has explicitly approved the plan before any build work begins

---

## Part 2: Scaffolding

Set up the Docker infrastructure, FastAPI backend in `backend/`, and start/stop scripts. A "hello world" static HTML page is served at `/` and a test API endpoint is reachable.

### Tasks
- [x] Create `backend/` structure: `main.py`, `pyproject.toml` (uv-managed)
- [x] Add FastAPI with a `GET /api/hello` endpoint returning `{"message": "hello"}`
- [x] Serve a temporary static `index.html` at `/` (placeholder until Part 3)
- [x] Write `Dockerfile`: single container, installs Python deps via uv, copies backend, exposes port 8000
- [x] Write `scripts/start.sh` (Mac/Linux) and `scripts/start.bat` (Windows): build and run the container
- [x] Write `scripts/stop.sh` and `scripts/stop.bat`: stop and remove the container
- [x] Write backend unit test confirming `GET /api/hello` returns 200 with expected JSON
- [x] Confirm `docker build` and `docker run` succeed locally
- [x] Confirm `GET /` returns HTML and `GET /api/hello` returns JSON

### Success criteria
- `docker build` completes without errors
- Container starts and serves traffic on port 8000
- `GET /` returns a valid HTML response
- `GET /api/hello` returns `{"message": "hello"}`
- Start/stop scripts work on Mac
- Backend unit test passes inside the container

---

## Part 3: Add in Frontend

The NextJS app is statically built and served via FastAPI so the Kanban board is live at `/`.

### Tasks
- [x] Add `output: 'export'` to `frontend/next.config.ts` for static export
- [x] Update `Dockerfile`: add Node build stage, run `npm ci && npm run build`, copy `frontend/out/` into the backend's static directory
- [x] Update FastAPI to mount the `frontend/out/` directory as static files at `/`
- [x] Remove the temporary placeholder `index.html`
- [x] Run all existing frontend unit tests (Vitest) and confirm they pass
- [x] Write a backend integration test confirming `GET /` returns HTML containing "Kanban Studio"
- [x] Confirm full `docker build` + run shows the Kanban board at `http://localhost:8000`

### Success criteria
- `docker build` succeeds with the two-stage build
- `GET /` returns the Kanban board HTML (contains "Kanban Studio")
- All existing frontend Vitest unit tests pass
- Backend integration test passes
- Drag-and-drop and column rename work in the browser

---

## Part 4: Add in a Fake User Sign-In Experience

Users must log in with hardcoded credentials (`user` / `password`) to access the board. A logout action returns them to the login page.

### Tasks
- [x] Add `POST /api/login` endpoint: validates `{"username": "user", "password": "password"}`, returns a signed session token (httpOnly cookie)
- [x] Add `POST /api/logout` endpoint: clears the session cookie
- [x] Add FastAPI middleware/dependency to protect all non-auth routes; unauthenticated requests to `/api/*` return 401
- [x] Create a login page in the NextJS frontend (`src/app/login/page.tsx`)
- [x] Add auth guard: on load, check session; redirect to `/login` if not authenticated
- [x] Add a logout button to the Kanban board header
- [x] Wire frontend login form to `POST /api/login`; on success, navigate to `/`
- [x] Wire logout button to `POST /api/logout`; on success, navigate to `/login`
- [x] Backend unit tests: login success, login failure (wrong credentials), logout, protected route without session
- [x] Frontend unit tests: login form renders, shows error on bad credentials
- [x] E2E test: full login → board visible → logout → redirected to login

### Success criteria
- `GET /` without a session redirects to the login page
- Login with wrong credentials returns an error message; board is not shown
- Login with `user` / `password` shows the Kanban board
- Logout clears the session and redirects to login
- All backend and frontend tests pass

---

## Part 5: Database Modeling

Propose a SQLite schema, document it, and get user sign-off before any database code is written.

### Tasks
- [x] Design SQLite schema supporting: users, boards (one per user for MVP), columns (ordered), cards (ordered within column, with title and details)
- [x] Save schema as `docs/schema.json` (table definitions with column names, types, constraints)
- [x] Write `docs/DATABASE.md` explaining the schema, relationships, and migration approach
- [x] Present schema to user for explicit sign-off

### Success criteria
- Schema supports multiple users (future-proofed)
- Schema preserves column order and card order within each column
- User has explicitly approved the schema before Part 6 begins

---

## Part 6: Backend API

Add full CRUD API routes for the Kanban board backed by SQLite. The database is auto-created on first run and seeded with default data for new users.

### Tasks
- [ ] Add SQLite initialization: create all tables on startup if they don't exist
- [ ] Add seed logic: on first login, create the user's board with 5 default columns and sample cards
- [ ] `GET /api/board` — returns the authenticated user's full board (columns in order, cards in order)
- [ ] `PATCH /api/columns/{column_id}` — rename a column
- [ ] `POST /api/cards` — create a card in a specified column
- [ ] `PATCH /api/cards/{card_id}` — update card title, details, column, or position
- [ ] `DELETE /api/cards/{card_id}` — delete a card
- [ ] All endpoints require authentication (reuse Part 4 dependency)
- [ ] Backend unit tests for every endpoint: happy path, auth failure, not-found cases
- [ ] Test that a fresh `docker run` (no existing DB) auto-creates the DB and seeds data

### Success criteria
- All 5 CRUD endpoints return correct data and status codes
- All endpoints reject unauthenticated requests with 401
- DB file is created automatically on first run
- New user's board is pre-seeded with default columns and cards
- All unit tests pass

---

## Part 7: Frontend + Backend Integration

The frontend reads from and writes to the backend API. The board is fully persistent.

### Tasks
- [ ] Create `src/lib/api.ts`: typed fetch wrappers for all board API endpoints
- [ ] Replace `initialData` hardcoded state in `KanbanBoard` with `GET /api/board` on mount
- [ ] Add loading state (show spinner or skeleton while board loads)
- [ ] Wire column rename (`PATCH /api/columns/{id}`) — optimistic update, revert on error
- [ ] Wire card add (`POST /api/cards`) — optimistic update, revert on error
- [ ] Wire card move/drag (`PATCH /api/cards/{id}`) — optimistic update, revert on error
- [ ] Wire card delete (`DELETE /api/cards/{id}`) — optimistic update, revert on error
- [ ] Update/replace frontend unit tests to mock API calls
- [ ] E2E tests: add card → refresh page → card persists; move card → refresh → position persists; rename column → refresh → name persists; delete card → refresh → card gone
- [ ] Test that data survives a full container restart (SQLite volume mount)

### Success criteria
- All board mutations persist across page refreshes
- Board data survives a full `docker stop` / `docker start` cycle
- All frontend unit tests pass with mocked API
- All E2E persistence tests pass
- No hardcoded demo data remains in the frontend

---

## Part 8: AI Connectivity

The backend can make a successful call to OpenRouter using the configured model.

### Tasks
- [ ] Add `openai` Python package to `pyproject.toml`
- [ ] Read `OPENROUTER_API_KEY` from environment (set via `.env` at container run time)
- [ ] Add `GET /api/ai/test` endpoint: sends `"What is 2+2?"` to OpenRouter using model `openai/gpt-oss-120b:free`, returns the raw response text
- [ ] Update `Dockerfile` / start scripts to pass `OPENROUTER_API_KEY` env var into the container
- [ ] Backend unit test: mock the OpenRouter call, confirm the endpoint returns 200 with a string response
- [ ] Manual smoke test: hit `GET /api/ai/test` and confirm a valid response arrives from OpenRouter

### Success criteria
- `GET /api/ai/test` returns a 200 response with the model's answer
- API key is not logged or exposed in responses
- Unit test with mocked OpenRouter passes
- Manual smoke test confirms live connectivity to OpenRouter

---

## Part 9: AI Chat Endpoint with Structured Outputs

The backend exposes a chat endpoint that always includes the current board state in context and returns structured output with an optional board update.

### Tasks
- [ ] Define Pydantic models for the AI response: `{ message: str, board_update: BoardUpdate | None }` where `BoardUpdate` mirrors the board data shape
- [ ] Add `POST /api/chat` endpoint: accepts `{ message: str, history: list[{role, content}] }`, fetches the user's current board, injects it into the system prompt, calls OpenRouter with structured output / tool use, returns the Pydantic response
- [ ] Ensure conversation history is passed to the model on each call
- [ ] Backend unit tests (mock OpenRouter): message-only response, message + full board update, message + partial board update, malformed model response handling
- [ ] Integration test: send a message asking to add a card; confirm `board_update` is non-null and contains the expected card

### Success criteria
- `POST /api/chat` returns `{ message: string, board_update: null | BoardUpdate }`
- Current board state is always included in the model's context
- Conversation history is maintained across calls
- All unit tests pass; integration test confirms board update is returned when appropriate

---

## Part 10: AI Chat Sidebar UI

A sidebar widget supports full AI chat. When the AI returns a board update, the Kanban refreshes automatically without a page reload.

### Tasks
- [ ] Add collapsible sidebar component (`src/components/AISidebar.tsx`)
- [ ] Add chat message list: displays user and assistant messages with appropriate styling
- [ ] Add message input and send button; disable while request is in-flight
- [ ] Wire to `POST /api/chat`; pass conversation history from frontend state
- [ ] On response: if `board_update` is non-null, merge it into board state (triggering a re-render)
- [ ] Add sidebar open/close toggle button to the Kanban board header
- [ ] Style sidebar to match the existing color scheme (CSS variables, same typography)
- [ ] Frontend unit tests: sidebar renders, sends message, displays response, applies board update
- [ ] E2E test: open sidebar, send "Add a card called Test Card to Backlog", confirm card appears on the board (using mocked API response)

### Success criteria
- Sidebar opens and closes cleanly without layout shift
- User can send a message and see the assistant's reply
- If the AI response includes a board update, the Kanban updates in real time without a page reload
- Conversation history is preserved within the session
- All unit and E2E tests pass
