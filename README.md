# TokenTracker for TRMNL

An unofficial TRMNL private plugin showing weekly TokenTracker usage, estimated cost, rank, daily token activity, top models and streak. Requires a public TokenTracker profile.

## Install

Build the flat import archive with `python3 scripts/build.py`, or download `tokentracker-trmnl.zip` from the repository. In TRMNL, open Plugins → Private Plugin → Import new. Enter your public profile URL or UUID in the TokenTracker profile field. Verify Polling URL is blank, Serverless is Python and refresh is hourly. Save and Force Refresh, then add the desired layout to your playlist.

## Data

TRMNL Serverless calls TokenTracker's public leaderboard profile endpoint with the configured UUID. The Python function removes heatmap and badge data and returns a small JSON object for Liquid. Private or anonymous profiles may be unavailable. Estimated cost is based on TokenTracker's model pricing and may differ from actual bills. No account credentials are needed. Data is sent to TokenTracker and processed by TRMNL.

## Development

Run `python3 scripts/build.py` and `python3 -m unittest discover -s tests -v`. The ZIP includes settings, Python and four Liquid layouts. Hosted TRMNL import and rendering still need verification. TokenTracker's endpoint may change.

This project is independent of TokenTracker and TRMNL.
