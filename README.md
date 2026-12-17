# Hyperprobe public collectors

This project checks official public RSS and Atom incident feeds and builds a status index.
Run `python collect.py` with Python 3.13. The output lists the latest public feed entry
and the number of entries per source. An entry can be maintenance or an update.
The downstream dashboard applies its own incident filters and date checks.
