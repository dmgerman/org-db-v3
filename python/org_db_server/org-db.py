#!/usr/bin/env python
"""Custom CLI for org-db server."""
import os
import sys
import argparse
import uvicorn


def main():
    """Parse custom CLI arguments and run uvicorn server."""
    parser = argparse.ArgumentParser(
        description="org-db v3 server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  org-db-server --db-dir /path/to/db
  org-db-server --db-dir /path/to/db --port 9000 --reload
  org-db-server --reload --org-dir ~/Documents/org --org-dir ~/Notes
  org-db-server --host 0.0.0.0 --workers 4
        """,
    )

    # Custom org-db arguments
    parser.add_argument(
        "--db-dir",
        type=str,
        default=None,
        help="Custom database directory (affects all db_path attributes)",
    )

    # Server configuration arguments
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Server host (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Server port (default: 8765)",
    )

    # Uvicorn options
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload on file changes",
    )
    parser.add_argument(
        "--org-dir",
        type=str,
        action="append",
        dest="org_dirs",
        help="Directory to monitor for org file changes (can be used multiple times)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of worker processes (default: 1)",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="info",
        choices=["critical", "error", "warning", "info", "debug"],
        help="Log level (default: info)",
    )

    args = parser.parse_args()

    # Set environment variable for custom db_dir before uvicorn imports modules
    if args.db_dir:
        os.environ["ORG_DB_DB_DIR"] = args.db_dir
        print(f"Using custom database directory: {args.db_dir}")

    # Prepare uvicorn arguments
    uvicorn_kwargs = {
        "host": args.host,
        "port": args.port,
        "reload": args.reload,
        "workers": args.workers,
        "log_level": args.log_level,
    }

    # Add reload_dirs if org_dirs specified
    if args.org_dirs:
        uvicorn_kwargs["reload_dirs"] = args.org_dirs
        print(f"Monitoring directories for changes: {', '.join(args.org_dirs)}")

    # Run uvicorn server programmatically
    uvicorn.run(
        "org_db_server.main:app",
        **uvicorn_kwargs,
    )


if __name__ == "__main__":
    main()
