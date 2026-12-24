"""25 odalı normal otelin geliştirme deneylerini çalıştır."""

from argparse import ArgumentParser
from pathlib import Path

from otel.report import write_report


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("sonuclar/kucuk-otel"))
    parser.add_argument("--tum-kayitlar", action="store_true", help="Her tohumun dakika verisini yaz")
    args = parser.parse_args()
    summary = write_report(args.output, all_traces=args.tum_kayitlar)
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.4f}"))


if __name__ == "__main__":
    main()
