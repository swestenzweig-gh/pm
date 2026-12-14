# Scripts

Start and stop scripts for running the app locally via Docker.

## Scripts

| File        | Platform    | Action                                      |
|-------------|-------------|---------------------------------------------|
| start.sh    | Mac / Linux | Builds image, stops any running container, starts fresh on port 8000 |
| stop.sh     | Mac / Linux | Stops and removes the running container     |
| start.bat   | Windows     | Same as start.sh                            |
| stop.bat    | Windows     | Same as stop.sh                             |

## Usage

```bash
# Mac / Linux
./scripts/start.sh
./scripts/stop.sh
```

The container is named `pm-app` and the image is tagged `pm-app`. Running `start.sh` always rebuilds the image from the current Dockerfile.

## Notes for agents

- When adding env vars (e.g. `OPENROUTER_API_KEY` in Part 8), update `start.sh` and `start.bat` to pass them through with `--env-file .env` on the `docker run` line.
- Do not hardcode secrets in these scripts.
