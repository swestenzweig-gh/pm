import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

USERNAME = "user"
PASSWORD = "password"

app = FastAPI()
# Sessions are signed with a per-process key, so a restart logs everyone out.
app.add_middleware(SessionMiddleware, secret_key=secrets.token_urlsafe(32))


class Credentials(BaseModel):
    username: str
    password: str


def require_user(request: Request) -> str:
    username = request.session.get("username")
    if username is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return username


@app.post("/api/login")
def login(credentials: Credentials, request: Request):
    if credentials.username != USERNAME or credentials.password != PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    request.session["username"] = credentials.username
    return {"username": credentials.username}


@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


api = APIRouter(prefix="/api", dependencies=[Depends(require_user)])


@api.get("/me")
def me(username: str = Depends(require_user)):
    return {"username": username}


@api.get("/hello")
def hello():
    return {"message": "hello"}


app.include_router(api)


class FrontendFiles(StaticFiles):
    # HTML must be revalidated on every load or browsers keep serving a stale
    # build after a rebuild; hashed JS/CSS assets can stay cached.
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.media_type == "text/html":
            response.headers["Cache-Control"] = "no-cache"
        return response


app.mount(
    "/",
    FrontendFiles(directory=Path(__file__).parent / "static", html=True, check_dir=False),
    name="static",
)
