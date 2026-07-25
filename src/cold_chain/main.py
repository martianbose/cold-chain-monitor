"""Command-line interface for the cold-chain monitor."""

import argparse
from datetime import timedelta

from .io import read_csv
from .reports import compliance_summary
from .simulator import simulate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cold-chain")
    subcommands = parser.add_subparsers(dest="command", required=True)

    simulate_command = subcommands.add_parser("simulate", help="simulate a shipment")
    simulate_command.add_argument(
        "--scenario",
        choices=("normal", "door-open", "cooling-failure"),
        default="normal",
    )
    simulate_command.add_argument("--minutes", type=int, default=30)
    simulate_command.add_argument("--shipment-id", default="SHP-DEMO")

    analyze_command = subcommands.add_parser("analyze", help="analyze a CSV file")
    analyze_command.add_argument("csv_file")

    for command in (simulate_command, analyze_command):
        command.add_argument("--lower", type=float, default=2.0)
        command.add_argument("--upper", type=float, default=8.0)
        command.add_argument("--minimum-minutes", type=float, default=5.0)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    readings = (
        simulate(
            shipment_id=args.shipment_id,
            minutes=args.minutes,
            scenario=args.scenario,
        )
        if args.command == "simulate"
        else read_csv(args.csv_file)
    )
    print(
        compliance_summary(
            readings,
            lower_c=args.lower,
            upper_c=args.upper,
            minimum_minutes=args.minimum_minutes,
        )
    )


if __name__ == "__main__":
    main()

