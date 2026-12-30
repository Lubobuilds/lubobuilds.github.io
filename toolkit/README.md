# Browser game toolkit

Eight small Python scripts for making, testing and shipping a browser game with no build step.

    pip install playwright pillow
    playwright install chromium

- `make_test_copy.py` makes a test copy with a hook for bots
- `run_battery.py` lets a bot play many matches
- `analyze_battery.py` sums up who won and why
- `qa_overflow.py` finds text that runs off a phone screen
- `make_pwa.py` makes the game work offline
- `check_pwa.py` proves it, with the network off
- `find_model.py` finds and downloads one 3D model from NVIDIA SimReady Assets (CC BY 4.0, credit needed)
- `usd_to_glb.py` turns that model into a small file for the browser, needs Blender

Built with Claude while making Geopolitical Empire. MIT license.
