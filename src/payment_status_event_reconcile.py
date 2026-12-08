"""Payment Status Event Reconcile."""
import argparse
import json
import sys
from pathlib import Path
ORDER = {"unseen": 0, "accepted": 1, "paid": 2}


def run(data):
    """Reconcile payment events for one order and return the audited status."""
    current, confirmations = "unseen", 0
    seen, journal = {}, []
    for event in data["events"]:
        event_id, status = event["id"], event["status"]
        if status not in ("accepted", "paid"):
            raise ValueError(f"unknown status: {status}")
        if event_id in seen and seen[event_id] != status:
            raise ValueError(f"conflicting event ID: {event_id}")
        if event_id in seen or status == current:
            effect = "duplicate"
        elif ORDER[status] < ORDER[current]:
            effect = "late"
        else:
            effect, current = "applied", status
            confirmations += status == "paid"
        seen[event_id] = status
        journal.append({"event": event_id, "status": status, "effect": effect})
    return {"status": current, "confirmations": confirmations, "journal": journal}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
