# MISBAR — Render deployment

## Files
- `app.py`: FastAPI application and original MISBAR interface/integration.
- `requirements.txt`: Python dependencies.
- `render.yaml`: Render Web Service configuration.
- `prepare_deploy.py`: adjusts `MISBAR/core/knowledge_manager.py` in this deployment copy only.

## Required Render environment variables
- `GEMINI_API_KEY`: Google Gemini API key.
- `MISBAR_ACCESS_KEY`: private access key sent by the browser as `X-MISBAR-Key`.

The browser asks for `MISBAR_ACCESS_KEY` on first API request and stores it in session storage. Never commit either secret.

## Important demo limitation
`MISBAR_DEMO_STATE` remains in process memory, as in the original integration. It resets when the service restarts or redeploys. Render's default filesystem is ephemeral; no persistent state storage has been added.
