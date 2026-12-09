# Daily Telugu Market Wrap — runbook for the scheduled run

Runs every NSE trading day at about 7 PM IST. Output: one Telugu YouTube video (4–5 min, 16:9) of that day's market, sent to Vedanth for review. **Nothing is ever posted or uploaded anywhere.** Show plan, cast and style rules: section "Daily Market Wrap" in `README.md`. The reference episode is `episodes/wrap-2026-11-18-te.json`.

## 0. Trading day?
Search "NSE holiday <today's date>". If NSE was closed today, stop and send one line: "No wrap today: NSE holiday (<name>)."

## 1. Set up (fresh session)
- Attach `toolsrift/marketsamachar-video` with push access, clone it, `git checkout faceoff-phase3`, then `npm ci` (or `npm install`) at the repo root.
- `pip install --break-system-packages kokoro-onnx soundfile librosa playwright` (skip what already imports). Chromium normally comes preinstalled (`PLAYWRIGHT_BROWSERS_PATH`). If it doesn't, run `python -m playwright install chromium`.
- `SARVAM_API_KEY` must be in the environment. If it is missing, stop and tell Vedanth to add it to the environment's variables. Never write the key into any file, commit or message.

## 2. Research today's close (facts only, every number from a source)
- **Index and sector closes:** WebFetch `https://www.marketsamachar.in/api/market-data` (closing values after 3:30 PM), and confirm them with a closing report (Business Today, Kotak Neo "Market Wrap <date>", Moneylife, Business Standard).
- **Nifty OHLC, breadth, top 3 gainers and losers:** Angel One "top gainers and losers on <date>"; the movers from `/api/stocks/movers`.
- **Corporate news:** results, orders, fundraises, regulator actions and brokerage views from that day (Business Standard, Moneycontrol, ET, NDTV Profit). Use 3–4 cards and keep each card's source.
- **Global:** Asia closes (Nikkei, Hang Seng), US futures or the previous US close, dollar index, and any big global event, each with its source.
- **Commodities and rupee:** MCX gold and silver near 3:30 PM, Brent, and the rupee close (PTI).
- **FII/DII:** today's provisional figures (NSE, published in the evening) plus the last 8–9 sessions. History is in the `feed` branch snapshots (`git show origin/feed:feed/<latest>.json`, key `fii_dii`).
- **Tomorrow:** IPOs opening or listing, big results, policy events, SEBI/RBI items.
- Also check marketsamachar.in's own pages for its headline stories of the day, so the video covers what the site covered.
- If two sources disagree, use the exchange or primary source. If a number can't be confirmed, leave it out.

## 3. Write the episode
- Copy `episodes/wrap-2026-11-18-te.json` to `episodes/wrap-<YYYY-MM-DD>-te.json`. Also make `data/wrap-<date>-te.json` (pair, asof, dataNote).
- **Story first:** pick the day's single biggest story as the hook (cold open) and let it decide the lead desk:
  - crash or rally → Arjun (Market Desk);
  - results or deal day → Meera (Corporate Desk);
  - gold, oil or rupee shock → Dr. Rao (Economy & Commodities);
  - global shock → Kabir (Global Desk).
  Reorder scenes to suit. Use one cross-desk two-shot where stories link. A quiet section gets one short scene or is skipped.
- **Variety:** check `history.json` and use a different `look`, `motion` and cold-open art or angle from the last 3 wraps. Change the number of the day, the order and the card kicker icons each day.
- **Script style (approved by Vedanth):**
  - Energetic Telugu-English the way Telugu business channels speak.
  - Numbers spoken as English words: "nine percent", "one fifty-nine points", "nine thousand crore rupees".
  - Market terms stay in English: market, rally, profit booking, top gainers, heatmap, upper circuit, IPO, foreign investors, crude oil, rupee.
  - Short punchy sentences with exclamations. At most 1–2 numbers per line; the screen shows the exact figures.
  - Priya opens, asks the desks questions, and closes with tomorrow's calendar and the CTA: subscribe + bell icon.
  - Educational only: no tips, no predictions, no price levels, no buy/sell.
- **On-screen text:** Telugu labels in the `txt` map, card texts in Telugu with English terms, a `source` on every scene, the bottom ticker, and the Telugu footer disclaimer.
- **Voices (approved, do not change):** keep the episode's `sarvam` block: Priya `pooja` (pace 1.12), Arjun `rohan` (1.1), Meera `ishita` (1.2), Kabir `dev` (1.05), Dr. Rao `ratan` (1.0); temperature 1.0 (Dr. Rao 0.85). Also keep `audio_dir` and `audio_norm_db: -19`.
- **Length:** at most 5:00 in total.

## 4. Voice, check, render
1. `cd faceoff && python tools/sarvam_tts.py episodes/wrap-<date>-te.json` (clips go to `audio/wrap-<date>-te/`).
2. `cd engine && python episode.py build ../episodes/wrap-<date>-te.json`. Total must be ≤ 300 s; if longer, trim lines and re-voice only those.
3. Layout check: `python render.py wrap-<date>-te snap <a time near the end of every scene>`. Look at the stills and fix any overlap, cut-off or empty screen before the full render.
4. `python render.py wrap-<date>-te full 3`, then `python mix.py wrap-<date>-te MarketSamachar_Market_Wrap_Telugu_<DD>_<Mon>_<YYYY>.mp4`.
5. Verify: duration, loudness about −14 to −16 LUFS, and frames sampled every ~30 s.

## 5. Deliver
- Re-check every number on screen against its source.
- Send the MP4 to Vedanth with a 2–3 line summary: the hook story, the lead desk and anything left out.
- Append the episode to `history.json` (slug, look, motion, opening, lead desk, angle, date).
- Commit the episode, data and history (not audio or out), and push `faceoff-phase3`.
