"""GROUP VPS primary entry point.

Hosting panels commonly expect a root-level app.py.  The complete legacy
implementation remains in pasted_script.py; this launcher delegates to it
without duplicating or disabling any of its handlers, storage, or features.
"""
from pasted_script import main


if __name__ == "__main__":
    main()
