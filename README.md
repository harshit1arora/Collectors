# Hyperprobe public collectors

This project checks official public RSS and Atom incident feeds and builds a status index.
Run `python collect.py` with Python 3.13. The output lists the latest public feed entry
and the number of entries per source. An entry can be maintenance or an update.
The downstream dashboard applies its own incident filters and date checks.

## Publication schedule

The report workflow builds the incident dashboard snapshot and static Excel files
every odd hour in India. A second scheduled check at 17 minutes past each odd hour
skips an already published slot. GitHub may start scheduled jobs late.

Only main on the original repository can use the publication environment. The private
renderer and historical data are required for the dashboard build. The public index
is independently reproducible without credentials. No pull request workflow runs
with deployment access. The publisher has no Apollo, OpenAI or Gmail credentials.

Run `python verify.py` with Python 3.13 and requests installed to check the live
daily, weekly and three leadership periods, including both static downloads.
An optional coverage timestamp argument waits for the corresponding Render deployment.
The comparison uses row multiplicities, source targets and IST start classifications.
Email cells must be blank in a new session.
