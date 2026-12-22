#!/usr/bin/env python3
"""Create a clean Odoo database with stock and x_lot_fine_weight installed."""

import argparse
import configparser
import re
import subprocess
import sys
from pathlib import Path

import psycopg2
from psycopg2 import OperationalError

ROOT = Path(__file__).resolve().parents[1]
MODULE = "x_lot_fine_weight"


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        default="x_lot_fine_weight_clean",
        help="new PostgreSQL database name (default: %(default)s)",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "odoo.conf",
        help="local Odoo configuration file (default: %(default)s)",
    )
    return parser.parse_args()


def read_database_options(config_path):
    config = configparser.ConfigParser()
    if not config.read(config_path):
        raise SystemExit(
            f"Odoo config not found: {config_path}. "
            "Create a local config using odoo.conf.example.",
        )
    if "options" not in config:
        raise SystemExit(f"Missing [options] section in Odoo config: {config_path}")
    return config["options"]


def check_database_is_available(database, options):
    connection_options = {
        "dbname": "postgres",
        "connect_timeout": 5,
    }
    for config_key, connection_key in (
        ("db_host", "host"),
        ("db_port", "port"),
        ("db_user", "user"),
        ("db_password", "password"),
    ):
        value = options.get(config_key, "").strip()
        if value and value.lower() not in ("false", "none"):
            connection_options[connection_key] = value

    try:
        connection = psycopg2.connect(**connection_options)
    except OperationalError as error:
        raise SystemExit(
            f"Cannot connect to PostgreSQL using settings from Odoo config: {error}",
        ) from error

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (database,),
            )
            if cursor.fetchone():
                raise SystemExit(
                    f"Database '{database}' already exists. "
                    "Choose a new name; this script never overwrites or deletes databases.",
                )
            cursor.execute(
                """
                SELECT rolcreatedb OR rolsuper
                FROM pg_roles
                WHERE rolname = current_user
                """,
            )
            row = cursor.fetchone()
            if not row or not row[0]:
                message = (
                    "The PostgreSQL user in Odoo config needs CREATEDB permission "
                    "to initialize a new database."
                )
                raise SystemExit(message)
    finally:
        connection.close()


def main():
    args = parse_args()
    if not re.fullmatch(r"[a-z0-9_]{1,63}", args.database):
        message = (
            "Database names must be 1-63 lowercase letters, numbers, or underscores."
        )
        raise SystemExit(message)

    config_path = args.config.resolve()
    odoo_bin = ROOT / "odoo-bin"
    if not odoo_bin.is_file():
        raise SystemExit(f"Odoo entry point not found: {odoo_bin}")

    options = read_database_options(config_path)
    check_database_is_available(args.database, options)

    command = [
        sys.executable,
        str(odoo_bin),
        "-c",
        str(config_path),
        "-d",
        args.database,
        "--without-demo",
        "-i",
        MODULE,
        "--stop-after-init",
    ]
    result = subprocess.run(command, cwd=ROOT, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)
    sys.stdout.write(
        f"Database '{args.database}' initialized with Odoo Base, stock, "
        f"and {MODULE}; demo data disabled.\n",
    )


if __name__ == "__main__":
    main()
