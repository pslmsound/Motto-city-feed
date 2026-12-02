# Motto City Feed

Daily event feed for the Motto by Hilton Nashville Downtown front desk city calendar.

- `feed.json` is read by the calendar on every desk PC. Do not edit by hand; a scheduled task rewrites it each morning.
- `build_feed.py` turns a tab-separated event list into `feed.json` with stable ids, so an event a desk agent deletes never comes back.
- Sources: Bridgestone Arena (brass), Music City Center when its month pages are current (teal).
