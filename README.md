# Chennai Avengers: Doomsday 2D tracker

A free GitHub Actions starter that searches the web for possible Chennai
`Avengers: Doomsday` regular-2D listings and sends candidate alerts to Telegram.

## Important limitation

This is a **discovery-based starter**, not a direct integration with BookMyShow,
District, PVR/INOX or theatre booking systems. Search engines may miss fresh
listings, return stale snippets, or delay indexing. A search result is not proof
of live seat availability. Alerts are therefore labelled **POSSIBLE LISTING**.
Open the source and verify the actual theatre page before treating a show as
confirmed. It deliberately rejects snippets mentioning 3D, IMAX or Infinity
Vision, and requires an explicit `2D`, Chennai, date and showtime in the result.

## GitHub secrets

Repository → Settings → Secrets and variables → Actions:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Do not put either value in source code or commit them.

## Install

1. Upload all files and folders from this project into the root of your GitHub
   repository. Make sure `.github/workflows/check.yml` is included.
2. Commit the upload to the `main` branch.
3. Open the **Actions** tab and enable workflows if GitHub asks.
4. Select **Chennai Doomsday 2D tracker** → **Run workflow** to test it.
5. Check Telegram for an alert only if a matching search result is found.

The scheduled workflow runs every 15 minutes. GitHub may delay scheduled runs;
it does not guarantee exact execution times. The script only performs checks
between 08:00 and 23:59 India time.

## Duplicate alerts

`seen.json` stores fingerprints of alerts already sent. GitHub Actions commits
updates to this file so the same result is not repeatedly sent.

## Scope

The starter searches web-indexed results for BookMyShow, District, PVR/INOX,
TicketNew and broader web listings. It is not exhaustive and should be expanded
with reliable theatre-specific feeds or official APIs where available.
