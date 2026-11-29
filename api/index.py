"""Point d'entree Vercel : expose l'application Flask du tableau de bord."""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "dashboard"))

from app import app  # noqa: E402,F401