#!/usr/bin/env python3
"""
Setup pystatis credentials from .env file.

This script reads REGIO_USERNAME and REGIO_PASSWORD from .env
and configures pystatis automatically.
"""

import os
import sys
from pathlib import Path
from configparser import ConfigParser

from dotenv import load_dotenv


def get_pystatis_config_path() -> Path:
    """Get pystatis config file path."""
    config_dir = os.getenv("PYSTATIS_CONFIG_DIR", str(Path.home() / ".pystatis"))
    return Path(config_dir) / "config.ini"


def setup_from_env():
    """Load credentials from .env and configure pystatis."""

    # Load .env file
    env_file = Path(".env")
    if not env_file.exists():
        print("✗ .env file not found!")
        print("\nPlease create .env from template:")
        print("  cp .env.example .env")
        print("\nThen add your credentials:")
        print("  REGIO_USERNAME=your_username")
        print("  REGIO_PASSWORD=your_password")
        return False

    print("Loading credentials from .env...")
    load_dotenv()

    username = os.getenv("REGIO_USERNAME")
    password = os.getenv("REGIO_PASSWORD")

    if not username or not password:
        print("✗ Missing credentials in .env!")
        print("\nPlease add to your .env file:")
        print("  REGIO_USERNAME=your_username")
        print("  REGIO_PASSWORD=your_password")
        return False

    print(f"✓ Found credentials for user: {username}")

    # Get config file path
    config_path = get_pystatis_config_path()
    config_dir = config_path.parent

    # Create config directory if it doesn't exist
    config_dir.mkdir(parents=True, exist_ok=True)

    # Load or create config
    config = ConfigParser()
    if config_path.exists():
        config.read(config_path)
        print(f"Updating existing config: {config_path}")
    else:
        print(f"Creating new config: {config_path}")

    # Ensure regio section exists
    if "regio" not in config:
        config.add_section("regio")

    # Set credentials
    config.set("regio", "username", username)
    config.set("regio", "password", password)

    # Write config
    with open(config_path, "w") as f:
        config.write(f)

    print("✓ pystatis configured successfully!")
    print(f"\nCredentials stored in: {config_path}")
    print("\nYou can now run:")
    print("  uv run python download_hebesatz.py")

    return True


if __name__ == "__main__":
    success = setup_from_env()
    sys.exit(0 if success else 1)
