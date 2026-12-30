# Telegram Channel Forwarder

Forwards eligible messages from a Telegram source channel to a target channel
once a day at 08:00 in the `Africa/Addis_Ababa` timezone, without showing the
original sender attribution.

## Deploy on Koyeb

1. Push this repository to GitHub.
2. In Koyeb, create an App and deploy from the GitHub repository.
3. Select **Worker** as the service type. Koyeb detects Python from
   `requirements.txt`.
4. Choose an `eco-nano` instance in a supported region.
5. Set the run command to:

   ```sh
   python scheduler.py
   ```

6. Add these environment variables to the Koyeb service:
   - `API_ID` — Telegram API ID.
   - `API_HASH` — Telegram API hash.
   - `SESSION_STRING` — Telegram session string generated locally by running
     `python generate_session.py`.
   - `SOURCE_CHANNEL` — optional; defaults to `@HABESHALISTS`.
   - `TARGET_CHANNEL` — optional; defaults to `@ETHIODIASPORATECH`.
   - `DATA_DIR` — optional; defaults to `data`.
7. Deploy and check the service logs to confirm the scheduler starts.

Keep the Worker running. It runs the forwarding task each day at 08:00 Addis
Ababa time. Store `API_HASH` and `SESSION_STRING` as secrets in Koyeb.

## Posting history and session file

The app creates `data/posted_ids.json` at runtime to track forwarded messages;
you do not need to create or commit this file. Koyeb `eco-nano` does not support
persistent volumes, so the history can be lost when the service restarts or is
redeployed. If that happens, messages may be forwarded again.

The app uses `SESSION_STRING`, not `user_session.session`. Keep the local
session file until you generate and verify the session string in Koyeb; then
the local file is no longer needed. Do not commit either credential.
