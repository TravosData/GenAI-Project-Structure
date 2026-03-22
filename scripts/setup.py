"""Environment setup script."""

import shutil
import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent

    env_file = root / ".env"
    if not env_file.exists():
        shutil.copy(root / ".env.example", env_file)
        print("Created .env from .env.example — edit it with your API keys.")

    subprocess.check_call([sys.executable, "-m", "pip", "install", "-e", str(root)])
    print("Setup complete.")


if __name__ == "__main__":
    main()
