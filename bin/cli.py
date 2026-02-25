#!/usr/bin/env python3
import sys
import argparse
import heiwa_sdk  # Verify SDK is importable

def main():
    parser = argparse.ArgumentParser(description="Heiwa Node CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Status Command
    status_parser = subparsers.add_parser("status", help="Check Node status")

    # Agent Command
    agent_parser = subparsers.add_parser("agent", help="Agent management")
    agent_parser.add_argument("action", choices=["start", "stop", "list"], help="Action to perform")
    agent_parser.add_argument("name", nargs="?", help="Agent name")

    args = parser.parse_args()

    if args.command == "status":
        print(f"✅ Heiwa Node: ONLINE")
        print(f"🔗 SDK Version: {heiwa_sdk.__file__}")
        print(f"📂 Workspace: {sys.prefix}")
    elif args.command == "agent":
        print(f"Agent management ({args.action}) not yet implemented.")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
