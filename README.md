# TokenTracker for TRMNL

An unofficial TRMNL private plugin showing weekly and monthly TokenTracker usage, estimated cost, rank, daily token activity, top models and monthly streak. Requires a public TokenTracker profile.

## Screenshots

Generated TRMNL review previews showing example public profile data. Values vary by profile and refresh time.

### Full · TRMNL X landscape

![TokenTracker Full layout](docs/screenshots/full-x.png)

### Half Vertical · TRMNL X portrait

<img src="docs/screenshots/half-vertical-x-portrait.png" alt="TokenTracker Half Vertical layout" width="360">

### Quadrant · TRMNL X landscape

<img src="docs/screenshots/quadrant-x.png" alt="TokenTracker Quadrant layout" width="480">

## Install

Build the flat import archive with `python3 scripts/build.py`, or download `tokentracker-trmnl.zip` from the repository. In TRMNL, open Plugins → Private Plugin → Import new. Enter your public profile URL or UUID in the TokenTracker profile field. Verify Strategy is Polling, both Polling URLs reference the profile field, Serverless is Python and refresh is hourly. The URLs are populated by the import settings; if editing an existing plugin, copy them from plugin/settings.yml and the Python from plugin/transform.py into the respective TRMNL editors, and update all four layouts. Save and Force Refresh, then add the desired layout to your playlist.

Daily chart labels show token usage and available estimated cost. The public profile endpoint currently supplies cost for the best day only. Other active days display a dash when cost is unavailable. Zero-token days display $0.00. Model usage uses compact M and B units.

## Data

TRMNL polling requests the public leaderboard profile endpoint twice, for week and month, using the configured UUID. Serverless reads IDX_0 and IDX_1 and summarizes the responses without network requests. Each polling response must fit TRMNL’s payload limit. The profile field accepts a public profile URL or UUID and is supplied by each installer. The charts use SVG bars with numeric dimensions. The endpoint reports streaks within the requested period. The monthly streak and best monthly streak are not lifetime streaks. Other period values can fall back to week, so the script checks the returned period. The API uses its own date boundaries and may lag local activity. The Python function removes heatmap and badge data and returns a small JSON object for Liquid. Private or anonymous profiles may be unavailable. Estimated cost is based on TokenTracker's model pricing and may differ from actual bills. No account credentials are needed. Data is sent to TokenTracker and processed by TRMNL.

## Development

Run `python3 scripts/build.py` and `python3 -m unittest discover -s tests -v`. The ZIP includes settings, Python and four Liquid layouts. Hosted TRMNL import and rendering still need verification. TokenTracker's endpoint may change.

This project is independent of TokenTracker and TRMNL.
