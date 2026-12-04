# Fetra

Home-screen launcher for the Fetra farm ledger. Open https://tamelasar-sketch.github.io/Fetra/ on an iPhone in Safari and tap "Install Fetra on iPhone".

## Fetra iPhone calendar

`fetra.ics` is the farm's spray, fertiliser and irrigation calendar (wheat, potato, clover), with an alert 3 days before (9 AM) and on the day (8 AM). Subscribe on the iPhone: Calendar → Calendars → Add Calendar → Add Subscription Calendar → `https://tamelasar-sketch.github.io/Fetra/fetra.ics` → name it Fetra and turn **Remove Alerts** off.

Rebuild: `python3 calendar/build_ics.py calendar/todos-snapshot.json fetra.ics` (snapshot = the app's to-dos).
