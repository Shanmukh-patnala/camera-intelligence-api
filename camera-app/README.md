# Camera Intelligence API

A FastAPI backend for a camera app with three capabilities:

1. **Face matching** — checks a scanned face against your own **private
   contacts database only**. If it's someone you've already added, you get
   their name/notes back. If not, it's reported as "unknown" so you can
   choose to add them.
2. **Object & clothing identification** — classifies what's in frame using
   a local pretrained model, with an optional pluggable web/visual search
   (SerpApi) for more specific results like brand/model.
3. **Language scan & translate** — OCRs any text in frame, detects the
   language, and translates it to your target language.

## Why no open-web face search?

Looking up a stranger's identity from their face via the internet is
non-consensual facial-recognition surveillance, regardless of which search
engine powers it. This backend deliberately limits face matching to people
**you've explicitly added** to your own contacts list. This is a design
boundary, not a missing feature — please don't wire the face endpoint up
to a web search API.

## Setup

```bash
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`face_recognition` depends on `dlib`, which needs CMake + a C++ compiler:

```bash
# macOS
brew install cmake
# Ubuntu/Debian
sudo apt-get install cmake build-essential
```

You'll also need `tesseract-ocr` installed on your system for the language
feature:

```bash
# macOS
brew install tesseract
# Ubuntu/Debian
sudo apt-get install tesseract-ocr
```

Copy `.env.example` to `.env` and fill in `SERPAPI_KEY` if you want the
optional object/clothing web search layer.

## Run

```bash
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for interactive Swagger docs.

## Endpoints

| Method | Path                    | Purpose                                   |
|--------|--------------------------|--------------------------------------------|
| POST   | `/faces/contacts`        | Add a person (name + photo) to your DB    |
| GET    | `/faces/contacts`        | List saved contacts                       |
| DELETE | `/faces/contacts/{id}`   | Remove a contact                          |
| POST   | `/faces/scan`            | Scan a face, match against contacts       |
| POST   | `/objects/scan`          | Identify an object or clothing item       |
| POST   | `/language/scan`         | OCR + detect language + translate         |

All scan endpoints accept `multipart/form-data` with an `image` file field.

## Deploy online for testing (Render, free tier)

This repo includes a `Dockerfile` and `render.yaml` so you can get a live
test URL in a few minutes, no server management needed.

1. Push this folder to a new GitHub repo (public or private).
2. Go to [render.com](https://render.com) → sign up (free, no card needed).
3. Click **New → Blueprint**, connect your GitHub repo. Render will read
   `render.yaml` automatically and configure everything.
4. Click **Apply** / **Create**. First build takes ~5-10 minutes (it's
   installing torch + dlib, so be patient).
5. Once live, your API is at `https://<your-service-name>.onrender.com`.
   Test it at `https://<your-service-name>.onrender.com/docs`.

**Notes for the free tier:**
- The free plan spins down after 15 minutes of inactivity — the first
  request after idling will be slow (~30-60s) while it wakes back up.
  Fine for testing, not for production use.
- SQLite data is **not persistent** on Render's free tier — the database
  resets on every redeploy/restart. Good enough for testing, but don't
  rely on it keeping your contacts. Swap to a managed Postgres (Render
  offers a free one) before using this for real.
- If you enable `SERPAPI_KEY`, add it under your service's
  **Environment** tab in the Render dashboard rather than committing it
  to the repo.

No GitHub yet? You can also drag-and-drop deploy by running
`render.yaml`'s equivalent manually: create a new **Web Service** on
Render, choose **Docker**, and point it at this folder via their CLI
(`render deploy`) instead of GitHub — GitHub is just the easiest path.

## Suggested upgrades (not yet built)

- Swap SQLite for Postgres in production (`DATABASE_URL` in `database.py`)
- Add auth (API keys or JWT) before exposing this publicly
- Store contact photos in cloud storage (S3/GCS) instead of local disk
- Add a `ScanHistory` write-through in each router for an activity feed
  (the model already exists in `models.py`)
- Rate-limit the `/objects/scan` endpoint if `SERPAPI_KEY` is set, since
  reverse-image search APIs are usually billed per call
- Add WebSocket support for live video-frame streaming instead of
  one-shot image uploads
