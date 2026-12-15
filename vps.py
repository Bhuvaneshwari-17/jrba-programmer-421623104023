"""Command-line tool for Vaigai Parcel Service."""
import argparse
import csv
import json
import os
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel

DEFAULT_ROADS = "data/roads.csv"


def load_bookings(path):
    """Read a bookings CSV; return (hub, rejected) where rejected is a list of
    {"line": n, "reason": text} dicts in file order."""
    hub = Hub("Tiruchirappalli")
    rejected = []
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        for row in reader:
            line = reader.line_num
            if line == 1 or not row:  # header, or empty line (still counted)
                continue
            values = [value.strip() for value in row]
            if len(values) != 5:
                rejected.append({"line": line,
                                 "reason": f"Expected 5 values but found {len(values)}"})
                continue
            parcel_id, sender, destination, weight_text, service = values
            try:
                weight = float(weight_text)
            except ValueError:
                rejected.append({"line": line,
                                 "reason": f"Weight is not a number: {weight_text!r}"})
                continue
            if weight.is_integer():
                weight = int(weight)
            try:
                hub.add(make_parcel(parcel_id, sender, destination, weight, service))
            except ValueError as error:
                rejected.append({"line": line, "reason": str(error)})
    return hub, rejected


def load_graph(path):
    """Read a roads CSV (from,to,km) and return the graph."""
    with open(path, newline="", encoding="utf-8") as handle:
        rows = [(r["from"].strip(), r["to"].strip(), int(r["km"]))
                for r in csv.DictReader(handle)]
    return build_graph(rows)


def cmd_summary(args):
    hub, rejected = load_bookings(args.bookings)
    by_service = {}
    for parcel in hub:
        by_service[parcel.service] = by_service.get(parcel.service, 0) + 1
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {sum(p.charge() for p in hub)}")
    print("By service: " + ", ".join(f"{name}={by_service[name]}" for name in sorted(by_service)))
    return 0


def cmd_export(args):
    hub, rejected = load_bookings(args.bookings)
    parcels = [p.to_dict() for p in hub]
    data = {
        "valid_count": len(parcels),
        "rejected": rejected,
        "total_charge": sum(p["charge"] for p in parcels),
        "parcels": parcels,
    }
    folder = os.path.dirname(args.output)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
    print(f"Wrote {args.output} ({len(parcels)} parcels)")
    return 0


def cmd_route(args):
    graph = load_graph(args.roads)
    km, path = shortest_route(graph, args.start, args.end)
    if km is None:
        print(f"No route from {args.start} to {args.end}")
    else:
        print(f"{' -> '.join(path)} ({km} km)")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="vps.py", description="Vaigai Parcel Service tool")
    commands = parser.add_subparsers(dest="command", required=True)

    summary = commands.add_parser("summary", help="print a summary of a bookings file")
    summary.add_argument("bookings")
    summary.set_defaults(func=cmd_summary)

    export = commands.add_parser("export", help="write bookings to a JSON file")
    export.add_argument("bookings")
    export.add_argument("output")
    export.set_defaults(func=cmd_export)

    route = commands.add_parser("route", help="find the shortest route between two towns")
    route.add_argument("start")
    route.add_argument("end")
    route.add_argument("--roads", default=DEFAULT_ROADS)
    route.set_defaults(func=cmd_route)
    return parser


def main(argv=None):
    """Run the tool and return the exit code."""
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
