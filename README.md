# Naukri headline refresh (runs on GitHub, laptop can be off)

Changes the wording of the Naukri resume headline a little, so the profile
shows as "recently updated". Nothing else on the profile is touched.

**When it runs (India time):**
- Weekdays: 8:33 AM, 12:33 PM, 4:33 PM, 8:33 PM
- Weekends: 11:33 AM, 7:33 PM

GitHub can start a run 5–30 minutes late. That is normal.

## Setup (about 10 minutes, one time)

1. Sign in to GitHub. Make a **new private repository** named `naukri-refresh`.
   Private matters: nobody else should see it.
2. Upload the three files from this folder, keeping the folders as they are:
   - `naukri_refresh.py`
   - `README.md`
   - `.github/workflows/naukri-refresh.yml`
3. In the repository: **Settings → Secrets and variables → Actions → New repository secret**.
   Add two secrets:
   - `NAUKRI_EMAIL` = your Naukri login email
   - `NAUKRI_PASSWORD` = your Naukri password
   GitHub stores these encrypted. They never appear in the code or the logs.
4. Test it: **Actions** tab → **Naukri headline refresh** → **Run workflow**.
   Green tick = it worked. Open the run to see which headline version was saved.

## If a run fails

Open the failed run and read the line that starts with `FAILED:`.
- **OTP**: Naukri wanted a code. Log in once from your phone or laptop, then run it again.
- **Captcha**: Naukri blocked this login. The laptop schedule still covers you.
- **Not found on the page**: Naukri changed its website. The script needs an update.
A screenshot of the failure is attached to the run for 3 days.

## After 15 January 2027

The headline says "Serving notice", which will no longer be true.
The script stops editing after that date. Change the five versions at the top
of `naukri_refresh.py` before turning it back on.

## Stop it

**Actions** tab → **Naukri headline refresh** → **⋯** → **Disable workflow**.
