#!/usr/bin/env python3
"""
AI Council — Multi-agent decision framework
Usage:
  python main.py
  python main.py "Should I build the thumbnail generator next?"
  python main.py "Should I raise prices?" --context "Currently at $12/mo Pro, $29/mo Premium. 50 free users, 3 paid."
"""

import sys
import argparse
from backend.orchestrator import run_council


def main():
    parser = argparse.ArgumentParser(
        description="AI Council — Multi-agent decision framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
  python main.py "Should I build the thumbnail generator next?"
  python main.py "Should I raise my prices?" --context "Currently $12/mo, 50 free users, 3 paid"
        """
    )
    parser.add_argument(
        "question",
        nargs="?",
        help="The decision or question to bring to the council"
    )
    parser.add_argument(
        "--context", "-c",
        default="",
        help="Additional context about your business or situation"
    )

    args = parser.parse_args()

    # If no question provided, prompt interactively
    if not args.question:
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║              AI COUNCIL — DECISION FRAMEWORK             ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print("\nBring any business decision to a council of 5 specialist AI agents.")
        print("They will debate it and deliver a clear recommendation.\n")
        question = input("What decision do you need help with?\n→ ").strip()
        if not question:
            print("No question provided. Exiting.")
            sys.exit(0)
        context = input("\nAny context to share? (press Enter to skip)\n→ ").strip()
    else:
        question = args.question
        context = args.context

    run_council(question, context)


if __name__ == "__main__":
    main()
