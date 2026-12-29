# Browser game toolkit

Six small Python scripts for testing and shipping a browser game with no build step.

    pip install playwright pillow
    playwright install chromium

- `make_test_copy.py` makes a test copy with a hook for bots
- `run_battery.py` lets a bot play many matches
- `analyze_battery.py` sums up who won and why
- `qa_overflow.py` finds text that runs off a phone screen
- `make_pwa.py` makes the game work offline
- `check_pwa.py` proves it, with the network off

Built with Claude while making Geopolitical Empire. MIT license.
