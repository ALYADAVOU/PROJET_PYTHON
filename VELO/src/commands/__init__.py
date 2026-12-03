"""Initialisation du projet Vélo."""

import json
from pathlib import Path
from urllib.request import urlopen

from velo.config import (
    CONFIG_PATH,
    DATA_DIR,
    DEFAULT_CONFIG,
    load_config,
    save_config,
)


def download_gbfs_files(gbfs_url: str, data_dir: Path) -> bool:
    """Télécharge les trois fichiers statiques du réseau GBFS."""

    required_files = [
        "system_information",
        "station_information",
        "vehicle_types",
    ]







    

    try:
        # Récupération du fichier qui répertorie les flux GBFS.
        with urlopen(gbfs_url, timeout=10) as response:
            manifest = json.load(response)

        feeds = manifest["data"]["feeds"]

        # Création du dossier réservé au réseau V'Lille.
        network_dir = data_dir / "vlille"
        network_dir.mkdir(parents=True, exist_ok=True)

        for file_name in required_files:
            feed = next(
                (item for item in feeds if item["name"] == file_name),
                None,
            )

            if feed is None:
                raise ValueError(f"Flux GBFS introuvable : {file_name}")

            # Téléchargement du fichier JSON.
            with urlopen(feed["url"], timeout=10) as response:
                content = json.load(response)

            file_path = network_dir / f"{file_name}.json"

            with file_path.open("w", encoding="utf-8") as fichier:
                json.dump(content, fichier, ensure_ascii=False, indent=4)

        return True

    except (OSError, ValueError, KeyError, StopIteration) as erreur:
        print(f"Attention : impossible de récupérer les données GBFS : {erreur}")
        return False


def init_command(force: bool = False) -> None:
    """Initialise la configuration et les dossiers du projet."""

    print("Initialisation de Vélo...")

    # Vérification de l'existence du fichier de configuration.
    if CONFIG_PATH.exists() and not force:
        print("Une configuration existe déjà : elle sera conservée.")

        try:
            config = load_config()
        except (ValueError, FileNotFoundError) as erreur:
            print(f"Erreur de configuration : {erreur}")
            return

    else:
        # Copie indépendante de la configuration par défaut.
        config = {
            section: valeurs.copy() for section, valeurs in DEFAULT_CONFIG.items()
        }

        config["data"]["folder"] = str(DATA_DIR)

        save_config(config)
        print(f"Configuration créée : {CONFIG_PATH}")

    # Récupération du dossier de données.
    data_folder = config["data"].get("folder")

    if not data_folder:
        data_folder = str(DATA_DIR)

    data_dir = Path(data_folder)

    # Création du dossier de données.
    data_dir.mkdir(parents=True, exist_ok=True)
    print(f"Dossier de données créé ou vérifié : {data_dir}")

    # Vérification de la connexion et téléchargement des fichiers.
    gbfs_url = config["network"]["gbfs_url"]

    if download_gbfs_files(gbfs_url, data_dir):
        print("Les trois fichiers GBFS ont été téléchargés avec succès.")
    else:
        print("L'initialisation continue malgré l'échec du téléchargement.")

    print("Initialisation terminée !")
