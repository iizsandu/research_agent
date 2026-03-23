"""
Entry point — run the research agent from the command line.

Usage:
    python -m research_agent.main "your research query"
    python -m research_agent.main "news web scraping techniques" --output report.md
"""
import argparse
import sys
from research_agent.pipeline import run


def main():
    parser = argparse.ArgumentParser(description="AI Research Intelligence Agent")
    parser.add_argument("query", type=str, help="Research query string")
    parser.add_argument(
        "--output", type=str, default=None,
        help="Optional file path to save the report (e.g. report.md)"
    )
    args = parser.parse_args()

    report = run(args.query)

    print("\n" + "="*60)
    print(report)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()
