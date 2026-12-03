import os
from pathlib import Path
import yaml

if os.name == "nt":
    CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "velo"
else:
    CONFIG_DIR = (
        Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "velo"
    )

CONFIG_PATH = CONFIG_DIR / "config.yaml"


def create_config_directory():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


DEFAULT_CONFIG = {
    "network": {
        "name": "V'Lille",
        "gbfs_url": "https://media.ilevia.fr/opendata/gbfs.json",
    },
    "data": {
        "folder": None,
    },
    "refresh": {
        "max_age_days": 7,
    },
    "collect": {
        "interval_seconds": 120,
    },
    "alerts": {
        "low_bikes": 2,
        "low_docks": 2,
    },
    "dashboard": {
        "refresh_seconds": 60,
    },
    "logging": {
        "level": "INFO",
    },
}


def save_config(config, path=CONFIG_PATH):
    create_config_directory()

    with open(path, "w", encoding="utf-8") as fichier:
        yaml.safe_dump(config, fichier, allow_unicode=True, sort_keys=False)


def load_config(path=CONFIG_PATH):
    try:
        with open(path, "r", encoding="utf-8") as fichier:
            config = yaml.safe_load(fichier)

    except FileNotFoundError:
        raise FileNotFoundError(
            f"Fichier de configuration introuvable : {path}. "
            "Veuillez exécuter velo init."
        )

    except yaml.YAMLError:
        raise ValueError("Le fichier config.yaml contient une erreur YAML.")

    validate_config(config)

    return config


def validate_config(config):
    if not isinstance(config, dict):
        raise ValueError("La configuration doit être un dictionnaire.")

    required_sections = [
        "network",
        "data",
        "refresh",
        "collect",
        "alerts",
        "dashboard",
        "logging",
    ]

    for section in required_sections:
        if section not in config or not isinstance(config[section], dict):
            raise ValueError(f"Section de configuration invalide : {section}")

    # Vérification du réseau
    if not config["network"].get("name"):
        raise ValueError("Le paramètre network.name est obligatoire.")

    if not config["network"].get("gbfs_url"):
        raise ValueError("Le paramètre network.gbfs_url est obligatoire.")

    # Vérification des durées
    if (
        not isinstance(config["refresh"].get("max_age_days"), int)
        or isinstance(config["refresh"].get("max_age_days"), bool)
        or config["refresh"]["max_age_days"] <= 0
    ):
        raise ValueError("refresh.max_age_days doit être un entier positif.")

    if (
        not isinstance(config["collect"].get("interval_seconds"), int)
        or isinstance(config["collect"].get("interval_seconds"), bool)
        or config["collect"]["interval_seconds"] < 60
    ):
        raise ValueError(
            "collect.interval_seconds doit être un entier supérieur ou égal à 60."
        )

    if (
        not isinstance(config["dashboard"].get("refresh_seconds"), int)
        or isinstance(config["dashboard"].get("refresh_seconds"), bool)
        or config["dashboard"]["refresh_seconds"] < 60
    ):
        raise ValueError(
            "dashboard.refresh_seconds doit être un entier supérieur ou égal à 60."
        )

    # Vérification des seuils d'alerte
    for setting in ["low_bikes", "low_docks"]:
        value = config["alerts"].get(setting)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"alerts.{setting} doit être un entier positif ou nul.")

    # Vérification du niveau de journalisation
    allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR"]
    if config["logging"].get("level") not in allowed_levels:
        raise ValueError("logging.level doit être DEBUG, INFO, WARNING ou ERROR.")

    return True
