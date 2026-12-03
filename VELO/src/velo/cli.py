"""Gestion des commandes du programme Vélo."""

import argparse

from commands.init import init_command


def main() -> None:
    """Point d'entrée de l'interface en ligne de commande."""

    parser = argparse.ArgumentParser(
        prog="velo",
        description="Outil de gestion du réseau de vélos V'Lille.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Commande init.
    init_parser = subparsers.add_parser(
        "init",
        help="Initialiser le projet Vélo.",
    )

    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Remplacer la configuration existante.",
    )

    args = parser.parse_args()

    if args.command == "init":
        init_command(force=args.force)
