# Config package init
import os
import yaml

CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))

def load_default_rules() -> dict:
    path = os.path.join(CONFIG_DIR, "default_rules.yaml")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}

def load_language_profiles() -> dict:
    path = os.path.join(CONFIG_DIR, "language_profiles.yaml")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}
