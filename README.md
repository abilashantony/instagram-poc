# Ranch — Instagram Automation PoC

A client-facing demo of Instagram social media automation built on the Instagram Graph API, FastAPI, and Gemini AI.

---

## Features

- **Live feed** — reads your own account's posts with real like and comment counts
- **Comment management** — view, post, and reply to comments on any post
- **AI reply assistant** — Gemini 1.5 Flash generates contextual replies and classifies comments (question / compliment / complaint / spam)
- **Business account lookup** — fetch the profile and recent posts of any public Instagram Business or Creator account
- **Hashtag search** — find recent public posts for any hashtag (rate-limited by Meta: 30 unique hashtags/week)
- **Mentions scanner** — detects posts where your account is photo/video tagged and comments on your posts that mention `@your_username`

---

## Project Structure

```
ranch-poc/
├── .env
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run.py
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── instagram.py
│   │   └── gemini.py
│   └── routers/
│       ├── __init__.py
│       ├── feed.py
│       ├── comments.py
│       ├── discovery.py
│       └── mentions.py
└── frontend/
    └── index.html
```

---

## Setup

### 1. Prerequisites

- Python 3.10+
- An Instagram Business or Creator account connected to a Meta App
- A valid Instagram Graph API access token with the following permissions:
  - `instagram_basic`
  - `instagram_manage_comments`
  - `instagram_manage_insights` (for business discovery)
  - `pages_show_list`
- A Google Gemini API key (paid tier recommended)

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Create a `.env` file in the project root:

```env
ACCESS_TOKEN=your_instagram_access_token_here
IG_USER_ID=your_ig_user_id_here
GEMINI_API_KEY=your_gemini_api_key_here
```

**Finding your IG User ID:** In the Meta Graph API Explorer, call `GET /me?fields=id` with your access token — the `id` field returned is your `IG_USER_ID`.

### 4. Set your Instagram username

In `app/routers/mentions.py`, update the `YOUR_USERNAME` constant:

```python
YOUR_USERNAME = "your_instagram_username_here"
```

### 5. Run the server

```bash
python run.py
```

Open your browser at: **http://localhost:8000**

---

## Running with Docker (recommended)

This is the fastest way to get the demo running on any machine without touching Python or pip.

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- Your `.env` file configured (see step 3 above)
- Your `app/routers/mentions.py` username updated (see step 4 above)

### 1. Build and start

From the project root (where `docker-compose.yml` lives):

```bash
docker compose up --build
```

This builds the image from the `Dockerfile` and starts the container. The first build takes about a minute while pip installs dependencies. Subsequent starts are instant.

Open your browser at: **http://localhost:8000**

### 2. Run in the background (detached mode)

```bash
docker compose up --build -d
```

The `-d` flag runs the container in the background. To check it is running:

```bash
docker compose ps
```

### 3. View logs

```bash
docker compose logs -f
```

Press `Ctrl+C` to stop following logs without stopping the container.

### 4. Stop the container

```bash
docker compose down
```

### 5. Rebuild after code changes

If you edit any Python file or `index.html`, rebuild the image:

```bash
docker compose up --build
```

Docker caches the `pip install` layer, so rebuilds after code-only changes take only a few seconds.

### What the Dockerfile does

- Uses `python:3.11-slim` as the base image (minimal footprint)
- Installs only `gcc` as a system dependency (needed for some pip packages)
- Copies `requirements.txt` first so pip's layer is cached and not re-run on every code change
- Runs the app as a non-root user (`ranch`) for basic container security
- Exposes port `8000`

### Environment variables in Docker

The `docker-compose.yml` uses `env_file: .env`, so your `.env` file is read automatically at startup. Never commit `.env` to version control — add it to `.gitignore`.

---

## Running locally (without Docker)

Follow the steps in the **Setup** section above, then run `python run.py`.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/feed/` | Own account's recent posts |
| `GET` | `/api/feed/{media_id}` | Single post details |
| `GET` | `/api/comments/{media_id}` | All comments on a post |
| `POST` | `/api/comments/{media_id}` | Post a new comment |
| `POST` | `/api/comments/{comment_id}/reply` | Reply to a comment |
| `POST` | `/api/comments/generate-reply` | Generate AI reply via Gemini |
| `GET` | `/api/discover/hashtag/{tag}` | Search posts by hashtag |
| `GET` | `/api/discover/account/{username}` | Business account lookup |
| `GET` | `/api/mentions/` | Tagged posts + @mention scan |

Auto-generated API docs are available at: **http://localhost:8000/docs**

---

## Demo Flow (for client presentation)

1. **My Feed tab** loads automatically — the client sees real posts from your Instagram account, with live like and comment counts. The metrics bar at the top fills in with total likes, total comments, and average likes per post.

2. **Click any post** → the app jumps to the Comments tab and loads all live comments on that post.

3. **Click ✦ AI Reply on any comment** → Gemini 1.5 Flash generates a contextual reply using both the comment text and the post caption as context. It also classifies the comment as question, compliment, complaint, or spam. The reply is fully editable before sending — all in one click.

4. **Manual commenting also works** — the client can type and post a comment directly from the Comments tab, or reply to any comment manually.

5. **Discovery tab** → type any public Instagram Business or Creator username (e.g. `nasa`) and see their profile stats and recent posts. Hashtag search is also available here, but displayed behind a rate-limit warning so the 30/week quota is not accidentally burned during the demo.

6. **Mentions tab** → scans all comments on your own posts for `@your_username` mentions, and also lists any posts where your account is photo or video tagged — surfaced in one place.

Everything shown hits the real Instagram Graph API against your live account. Nothing is mocked or stubbed.

---

## Important Limits (Instagram Graph API)

| Limit | Detail |
|-------|--------|
| Hashtag search | 30 unique hashtags per week per IG user — use sparingly |
| Business discovery | Only works for public Business or Creator accounts |
| Access token expiry | Long-lived tokens last 60 days — refresh before the demo |
| Comment posting | Instagram may rate-limit rapid successive posts |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + uvicorn |
| Instagram API | httpx (async HTTP) |
| AI replies | Google Gemini 1.5 Flash (`google-generativeai`) |
| Frontend | Single-file HTML/CSS/JS (no build step) |
| Config | pydantic-settings + python-dotenv |
| Containerisation | Docker + Docker Compose |

---

## Troubleshooting

**`Error loading feed`** — Check that `ACCESS_TOKEN` and `IG_USER_ID` in `.env` are correct and that the token has not expired.

**`Business discovery returns error code 10`** — Your token needs the `instagram_manage_insights` permission scope. Regenerate it in the Meta Graph API Explorer with that scope added.

**`Hashtag search returns error`** — You may have hit the 30 unique hashtag/week limit, or the hashtag has no recent public posts.

**Gemini returns empty reply** — Verify `GEMINI_API_KEY` is valid and the model `gemini-1.5-flash` is accessible on your account tier.

**`docker compose up` fails with port conflict** — Another process is already using port 8000. Either stop that process, or change the port mapping in `docker-compose.yml` from `"8000:8000"` to e.g. `"8080:8000"` and open `http://localhost:8080` instead.

**Container starts but feed shows an error** — Run `docker compose logs -f` to see the full Python traceback. The most common cause is a missing or malformed `.env` file.