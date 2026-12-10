# x-multiposter — Project Handoff Guide

## 1. Project Location & Files
- **Folder:** `/storage/emulated/0/Documents/x-multiposter`
- **Live Render URL:** `https://x-multiposter.onrender.com`
- **Main Files:**
  - `main.py` — FastAPI backend, scheduler, Threads posting engine, fake video card renderer (`/v/{card_id}`, `/v/img/{card_id}`), click analytics, multi-user auth
  - `index.html` & `templates/index.html` — Frontend dashboard UI (kept in sync; `main.py` also copies `index.html` to `templates/index.html` on startup)
  - `templates_pool/` — 10 pre-loaded illusion template images (`template_1` .. `template_10`) with play buttons already baked into the images
  - `requirements.txt`, `Procfile`, `users.json`, `cards.json`

## 2. Strict Project Rules & Constraints
- **Language:** Always reply to the user in **Hindi / Hinglish**.
- **Do NOT Modify:**
  - Do NOT alter the Login screen (`#lockScreen`) or break multi-user isolation (`user_data/<username>/`).
  - Do NOT alter or break the Owner Master Panel (`/api/admin/master-data`, code `102005`).
- **Fake Video Card Templates:**
  - Use `templates_pool/` (all 10 images rotate randomly in Auto-Pilot).
  - Keep `play_button=False` when calling `generate_video_overlay_image(...)` for these templates because the play button is already drawn inside the images.
  - Only stamp the random bottom-right duration timestamp (`08:10` to `19:59`).
- **Monetization & Schedule Config (`DEFAULT_AUTOPILOT` in `main.py` & UI in `index.html`):**
  - Default `target_url`: `https://auctionr.org/4/ac432ecf11ec96f14c3bd44473ca1ec9`
  - Default `interval_minutes`: `360` (every 6 hours / 4 posts per day).

## 3. Current Status & Open Issue
- **Open Issue:** User reported that Threads posting is still failing (`post nahi ho rha hai`).
- **Recent Local Changes (in `main.py`, NOT yet pushed to GitHub/Render unless user uploaded them):**
  - Updated `publish_threads_post` in `main.py` to:
    1. Fetch genuine `csrftoken` from `https://www.threads.net/`.
    2. Attempt `https://www.threads.net/api/v1/text_post_app/complete_onboarding/` (`import_from_instagram: true`) for Instagram-only cookies without an activated Threads profile.
    3. Use `https://www.threads.net/api/v1/media/configure_text_only_post/` and `https://i.instagram.com/api/v1/media/configure_text_only_post/` with `audience`, `creator_geo_gating_info`, `is_upload_type_override_allowed`, and `should_include_permalink`.
  - Fixed `saved_image_path = temp_file.name` in `/api/post-single`.
- **Important Deployment Note:**
  - There is NO `.git` repository inside `/storage/emulated/0/Documents/x-multiposter`. The user uploads updated files (`main.py`, `index.html`, `templates_pool/`, etc.) manually via GitHub.com web UI to auto-deploy on Render (`https://x-multiposter.onrender.com`).
  - Also verify the exact HTTP error returned by Meta Threads API when testing with the user's real cookie (e.g., whether Render is still running old code, or Meta is blocking datacenter IP / requiring Bloks/GraphQL/signed payload / checkpoint).
