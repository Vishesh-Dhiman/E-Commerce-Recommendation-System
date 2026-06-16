#!/usr/bin/env python3
"""
EMobiles All-In-One Startup

This script performs the following tasks:
1. Verifies required data files and template files
2. Builds CSV-backed product data if needed
3. Trains recommendation models via ml_trainer.py
4. Starts the Flask application
"""

import os
import sys
import time

from dotenv import load_dotenv
from verify import check_data, check_dependencies, check_templates
from db_manager import initialize_all
from ml_trainer import train_all


def ensure_environment():
    print("\n=== EMobiles Startup ===\n")
    if not check_dependencies():
        print("\n⚠️ Dependencies missing. Installing required packages...")
        code = os.system("pip install -r requirements.txt")
        if code != 0:
            print("\n❌ Failed to install dependencies. Please install them manually and rerun start.py")
            sys.exit(1)
        if not check_dependencies():
            print("\n❌ Dependencies still missing after install. Aborting.")
            sys.exit(1)
    if not check_data():
        print("\n⚠️ Data verification failed. Rebuilding data from CSV...")
        initialize_all()
        if not check_data():
            print("\n❌ Data rebuild failed. Please fix your dataset files and rerun.")
            sys.exit(1)
    else:
        print("\n✅ Data verification passed.")
    check_templates()


def should_train_models():
    if os.environ.get("FORCE_TRAIN", "false").lower() in ("1", "true", "yes"):  # allow override
        return True
    required = ["models/tfidf_model.pkl", "models/cf_model.pkl", "models/interest_model.pkl"]
    return not all(os.path.exists(path) for path in required)


def main():
    load_dotenv()
    ensure_environment()
    print("\n=== Preparing data and models ===")
    initialize_all()
    if should_train_models():
        print("\n=== Training recommendation models ===")
        train_all(verbose=True)
    else:
        print("\n✅ Models already present. Skipping retrain.")

    print("\n=== Starting Flask app ===")
    os.environ.setdefault("FLASK_ENV", "development")
    from app import app
    app.run(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🚪 Shutdown requested. Exiting.")
        sys.exit(0)
