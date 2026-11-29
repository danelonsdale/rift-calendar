# rift-calendar

Live training calendar for Dane's ride at The Rift (200 km gravel, Hvolsvöllur, Iceland, race day 2027-07-24).
The base plan is fixed; the record of what actually happened lives in `data/overrides.json`.

- `engine/base.py`: base 34-week plan (Nov 30 2026 → Jul 24 2027). Don't edit to log workouts.
- `data/overrides.json`: ordered list of ops (done / missed / move / swap / replace / drop / shoot_week / note). Ops are documented at the top of `engine/build.py`. Append only; never rewrite history.
- `data/state.json`: `last_synced`, the last date fully reconciled against Strava.
- `python3 engine/build.py` regenerates `rift.ics` (the subscribed calendar feed), `schedule.json` and `page/index.html`.
- The feed is public at https://raw.githubusercontent.com/danelonsdale/rift-calendar/main/rift.ics. Keep it training-only: no labs, medications or other medical details in any op text.
- Daily page artifact: slug `d897c073-9d89-4ea4-bf7c-617d75febfa9` (https://claude.ai/artifact/TkFsWafNs4jhYQ52693UWU). Republish `page/index.html` to it as `index.html` after every build (publish_files, mode patch, base_version from get_artifact).
- Full plan doc: https://claude.ai/artifact/VZrcpN2kVqgkvq57td7rSm

## Nightly sync procedure

1. `git pull`. Read `data/state.json` and `schedule.json`.
2. Pull Strava activities from `last_synced` through today (Strava MCP `list_activities`). Rides = Ride, GravelRide, VirtualRide, MountainBikeRide. Strength = WeightTraining, Workout.
3. For each plan day from `last_synced + 1` through today:
   - A ride of at least about 70% of the planned minutes (or the planned interval session evidently done) → `done` with a short `actual` ("Zwift 62 min, NP 210 W").
   - Nothing logged → `missed`, then apply the rules below.
   - If a ride clearly matches a different day's session this same week (e.g. long ride done Friday), log it `done` on the day it happened via `replace` + `done`, and `drop` the session it replaced later in the week.
   - Today: only log if something is already uploaded; never mark today missed.
4. Rescheduling rules (in order):
   - Never move anything into a later training week. Weeks are anchored to race day.
   - Missed **long ride** → move to the next day in the same week (usually Sunday), replacing that day's ride. If none is left, drop it.
   - Missed **quality** (FTP test, tempo, sweet spot, threshold, VO2, openers) → move to the next day in the same week that is 24 h+ from any other quality session or long ride. Replace an easy ride or an off day. If no slot, drop it. FTP tests get priority over other quality.
   - Missed **Z2 / easy ride** → don't move it. Missed hours are not made up.
   - Missed **strength** → move once to the next day in the week without strength, not the day before the long ride. Otherwise drop.
   - Recovery weeks and race week: never add load.
   - Two or more key sessions missed in one week, or a whole week missed → do not change the base plan. Push-notify Dane suggesting he repeat the week, and wait for his answer.
5. `python3 engine/build.py`, commit ("sync YYYY-MM-DD: …") and push to main. Update `data/state.json`.
6. Republish the daily page.
7. If anything was moved or dropped, send Dane one short push notification saying what changed. If everything was done as planned, stay silent.

Dane can also message changes directly ("shoot week starting Mon Dec 14", "swap Tue/Thu", "skip tomorrow"). Apply them as ops the same way, build, push, republish.

## Activity review (on request — no automatic polling)

Run this when Dane says he finished an activity. It also picks up any earlier unreviewed activities in his Strava history.

1. `git pull`. Read `data/state.json` → `last_reviewed_start` (ISO UTC start time of the newest activity already reviewed).
2. Strava `list_activities`; keep only activities starting after `last_reviewed_start`. None → stop silently, change nothing, no commit.
3. For each new activity, oldest first: pull `get_activity_performance` (and streams if useful) and the planned session for that date from `schedule.json`. Write a short review:
   - one line: what it was vs. what was planned (duration, type)
   - execution: time in zone, interval hits/misses against the session's % FTP targets, pacing drift, cadence if notable
   - fueling check on rides over 90 min if Dane logged it in the description
   - one concrete note for the next session
   Keep it under ~80 words. Peer tone, no hype.
4. Reply with each review in the conversation (push notification only if he's away) (title like "Tue W1 FTP test — reviewed"). Do not write reviews into this public repo.
5. Set `last_reviewed_start` to the newest reviewed activity's start time, commit ("review state") and push. Don't log done/missed here; the nightly sync does that.
