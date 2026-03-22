"""CLI interface for the project checkpoint system.

Usage:
    python scripts/checkpoint.py create ["message"]
    python scripts/checkpoint.py list [--verbose]
    python scripts/checkpoint.py diff <checkpoint-id>
    python scripts/checkpoint.py rollback <checkpoint-id> [--no-safety]
    python scripts/checkpoint.py prune [--keep N]
    python scripts/checkpoint.py status
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.common.checkpoint_manager import CheckpointManager


def cmd_create(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    message = " ".join(args.message) if args.message else ""
    result = mgr.create(message)

    if result.get("id") is None:
        print(f"  {result['message']}")
        return

    cp_type = result["type"].upper()
    print(f"  Checkpoint created: {result['id']} [{cp_type}]")
    print(f"  Message:  {result['message']}")
    print(f"  Files:    {result['files_total']} total "
          f"(+{result['files_added']} added, "
          f"~{result['files_modified']} modified, "
          f"-{result['files_deleted']} deleted)")
    print(f"  Size:     {result['size_bytes']:,} bytes")
    print(f"  Time:     {result['timestamp']}")


def cmd_list(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    entries = mgr.list_checkpoints(verbose=args.verbose)

    if not entries:
        print("  No checkpoints found. Run 'checkpoint create' to create one.")
        return

    print(f"  {'ID':<10} {'Type':<12} {'Timestamp':<22} {'Changes':<20} Message")
    print(f"  {'-'*10} {'-'*12} {'-'*22} {'-'*20} {'-'*30}")

    for e in entries:
        changes = f"+{e['files_added']} ~{e['files_modified']} -{e['files_deleted']}"
        ts = e["timestamp"][:19].replace("T", " ")
        msg = e["message"][:40]
        print(f"  {e['id']:<10} {e['type']:<12} {ts:<22} {changes:<20} {msg}")

        if args.verbose and "changeset" in e:
            cs = e["changeset"]
            if cs["added"]:
                for f in cs["added"][:5]:
                    print(f"    + {f}")
                if len(cs["added"]) > 5:
                    print(f"    ... and {len(cs['added']) - 5} more added")
            if cs["modified"]:
                for f in cs["modified"][:5]:
                    print(f"    ~ {f}")
                if len(cs["modified"]) > 5:
                    print(f"    ... and {len(cs['modified']) - 5} more modified")
            if cs["deleted"]:
                for f in cs["deleted"][:5]:
                    print(f"    - {f}")
                if len(cs["deleted"]) > 5:
                    print(f"    ... and {len(cs['deleted']) - 5} more deleted")


def cmd_diff(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    try:
        result = mgr.diff(args.checkpoint_id)
    except FileNotFoundError as e:
        print(f"  Error: {e}")
        sys.exit(1)

    cp = result["checkpoint"]
    cs = result["changeset"]

    if cp:
        print(f"  Checkpoint: {cp['id']} ({cp['type']})")
        print(f"  Timestamp:  {cp['timestamp'][:19].replace('T', ' ')}")
        print(f"  Message:    {cp['message']}")
        print()

    if cs["added"]:
        print(f"  Added ({len(cs['added'])}):")
        for f in cs["added"]:
            print(f"    + {f}")
    if cs["modified"]:
        print(f"  Modified ({len(cs['modified'])}):")
        for f in cs["modified"]:
            print(f"    ~ {f}")
    if cs["deleted"]:
        print(f"  Deleted ({len(cs['deleted'])}):")
        for f in cs["deleted"]:
            print(f"    - {f}")

    if not cs["added"] and not cs["modified"] and not cs["deleted"]:
        print("  No changes in this checkpoint.")


def cmd_rollback(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    target = args.checkpoint_id

    log = mgr.list_checkpoints()
    entry = next((e for e in log if e["id"] == target), None)
    if not entry:
        print(f"  Error: Checkpoint {target} not found")
        sys.exit(1)

    print(f"  Rolling back to: {target}")
    print(f"  Checkpoint date:  {entry['timestamp'][:19].replace('T', ' ')}")
    print(f"  Message:          {entry['message']}")

    if not args.yes:
        confirm = input("\n  Are you sure? This will overwrite current files. [y/N] ")
        if confirm.lower() not in ("y", "yes"):
            print("  Rollback cancelled.")
            return

    try:
        result = mgr.rollback(target, skip_safety=args.no_safety)
    except (ValueError, FileNotFoundError) as e:
        print(f"  Error: {e}")
        sys.exit(1)

    print(f"\n  Rollback complete!")
    print(f"  Restored: {result['files_restored']} files")
    print(f"  Removed:  {result['files_removed']} files")
    print(f"  Chain:    {' -> '.join(result['chain'])}")


def cmd_prune(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    keep = args.keep

    log = mgr.list_checkpoints()
    to_remove = len(log) - keep if len(log) > keep else 0

    if to_remove == 0:
        print(f"  Nothing to prune. {len(log)} checkpoints (keeping {keep}).")
        return

    print(f"  Will remove {to_remove} oldest checkpoints (keeping {keep}).")

    if not args.yes:
        confirm = input("  Continue? [y/N] ")
        if confirm.lower() not in ("y", "yes"):
            print("  Prune cancelled.")
            return

    result = mgr.prune(keep=keep)
    print(f"  Pruned {result['pruned']} checkpoints. {result['remaining']} remaining.")


def cmd_status(mgr: CheckpointManager, args: argparse.Namespace) -> None:
    status = mgr.get_status()

    if status["latest"] is None:
        print("  No checkpoints yet. Run 'checkpoint create' to create one.")
        return

    latest = status["latest"]
    print(f"  Latest checkpoint: {latest['id']} ({latest['type']})")
    print(f"  Created:           {latest['timestamp'][:19].replace('T', ' ')}")
    print(f"  Message:           {latest['message']}")
    print(f"  Total checkpoints: {status['total_checkpoints']}")

    if status["pending_changes"] is not None and status["pending_changes"] > 0:
        print(f"\n  Pending changes:   {status['pending_changes']} files changed since last checkpoint")
        cs = status["changes"]
        if cs:
            if cs["added"]:
                print(f"    +{len(cs['added'])} added")
            if cs["modified"]:
                print(f"    ~{len(cs['modified'])} modified")
            if cs["deleted"]:
                print(f"    -{len(cs['deleted'])} deleted")
    else:
        print(f"\n  No changes since last checkpoint.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="checkpoint",
        description="Project checkpoint manager: create, list, rollback, and prune local snapshots.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    p_create = subparsers.add_parser("create", help="Create a new checkpoint")
    p_create.add_argument("message", nargs="*", help="Checkpoint description")

    p_list = subparsers.add_parser("list", help="List all checkpoints")
    p_list.add_argument("--verbose", "-v", action="store_true", help="Show file-level changes")

    p_diff = subparsers.add_parser("diff", help="Show changes in a checkpoint")
    p_diff.add_argument("checkpoint_id", help="Checkpoint ID (e.g. CP-003)")

    p_rollback = subparsers.add_parser("rollback", help="Rollback to a checkpoint")
    p_rollback.add_argument("checkpoint_id", help="Checkpoint ID to rollback to")
    p_rollback.add_argument("--no-safety", action="store_true",
                            help="Skip creating a safety checkpoint before rollback")
    p_rollback.add_argument("-y", "--yes", action="store_true", help="Skip confirmation prompt")

    p_prune = subparsers.add_parser("prune", help="Remove old checkpoints")
    p_prune.add_argument("--keep", type=int, default=10, help="Number of checkpoints to keep (default: 10)")
    p_prune.add_argument("-y", "--yes", action="store_true", help="Skip confirmation prompt")

    p_status = subparsers.add_parser("status", help="Show checkpoint status")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    project_root = Path(__file__).resolve().parent.parent
    mgr = CheckpointManager(project_root)

    commands = {
        "create": cmd_create,
        "list": cmd_list,
        "diff": cmd_diff,
        "rollback": cmd_rollback,
        "prune": cmd_prune,
        "status": cmd_status,
    }

    commands[args.command](mgr, args)


if __name__ == "__main__":
    main()
