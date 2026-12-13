"""Configuration de connexion Jira lue dans les variables d'environnement (.env),
erreurs de configuration / d'API et nom affiché de l'application.

Extrait de services/jira_client.py, qui réexporte ces noms."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


PLACEHOLDER_VALUES = ("your-domain.atlassian.net", "your_api_token_here", "your_email@example.com")


class JiraConfigError(RuntimeError):
    """Levée quand la configuration Jira (URL/token/projet) est incomplète."""


class JiraAPIError(RuntimeError):
    """Levée quand l'API Jira répond avec un statut d'erreur HTTP."""


def get_app_name() -> str:
    """
    Lit JIRA_APP_NAME directement (sans passer par JiraConfig.from_env, qui
    exige URL/token/projet). Utilisé pour le titre des pages, qui doit
    pouvoir s'afficher même avant que le reste de la configuration Jira ne
    soit renseigné (ex: première ouverture de l'app, .env pas encore rempli).
    """
    return os.getenv("JIRA_APP_NAME", "").strip() or "Jira Analytics"


@dataclass
class JiraConfig:
    url: str
    project: str
    token: str
    email: Optional[str] = None
    timeout: int = 90
    verify_ssl: bool = True
    page_size: int = 50
    max_workers: int = 4
    jql_override: Optional[str] = None
    app_name: str = "Jira Analytics"

    @classmethod
    def from_env(cls) -> "JiraConfig":
        url = os.getenv("JIRA_URL", "").rstrip("/")
        project = os.getenv("JIRA_PROJECT", "").strip()
        token = os.getenv("JIRA_TOKEN", "").strip()
        email = os.getenv("JIRA_EMAIL", "").strip() or None

        # JIRA_JQL : filtre JQL personnalisé complet (ex: "project in (A, B) AND
        # sprint in openSprints()" ou "filter = 12345"). S'il est renseigné, il
        # remplace entièrement la construction automatique à partir de
        # JIRA_PROJECT — utile pour un board multi-projets, un filtre Jira
        # existant, ou toute restriction spécifique (composant, label...).
        jql_override = os.getenv("JIRA_JQL", "").strip() or None
        # Liste de tickets choisie depuis l'Accueil (ticket_scope.json) : prioritaire sur le .env.
        from services.ticket_scope import apply_scope
        project, jql_override = apply_scope(project, jql_override)

        # JIRA_APP_NAME : nom affiché dans les titres de pages et l'en-tête de
        # l'application (par défaut générique "Jira Analytics"). Permet de
        # réutiliser l'application sur un autre projet/équipe sans modifier le
        # code, juste le .env.
        app_name = os.getenv("JIRA_APP_NAME", "").strip() or "Jira Analytics"

        # JIRA_TIMEOUT : délai max (en secondes) par requête HTTP. Sur certains
        # réseaux d'entreprise (VPN, proxy, instance Jira sous forte charge),
        # 30s ne suffit pas : on met 90s par défaut, ajustable via l'env.
        try:
            timeout = int(os.getenv("JIRA_TIMEOUT", "90"))
        except ValueError:
            timeout = 90

        # JIRA_VERIFY_SSL=false permet de désactiver la vérification du
        # certificat (utile derrière certains proxys d'entreprise avec
        # certificat auto-signé). À utiliser avec prudence.
        verify_ssl = os.getenv("JIRA_VERIFY_SSL", "true").strip().lower() not in (
            "false",
            "0",
            "no",
        )

        # JIRA_PAGE_SIZE : nombre de tickets récupérés par requête HTTP.
        try:
            page_size = int(os.getenv("JIRA_PAGE_SIZE", "50"))
        except ValueError:
            page_size = 50

        # JIRA_MAX_WORKERS : nombre de requêtes exécutées en parallèle lors de
        # la récupération de gros volumes de tickets (ex: 2000). Accélère
        # nettement le chargement, au prix d'une charge un peu plus élevée sur
        # le serveur Jira. Mettre à 1 pour revenir à un chargement séquentiel.
        try:
            max_workers = int(os.getenv("JIRA_MAX_WORKERS", "4"))
        except ValueError:
            max_workers = 4

        # JIRA_PROJECT n'est requis que si aucun JIRA_JQL n'est fourni (le JQL
        # personnalisé peut se passer entièrement de la notion de "projet").
        missing = [
            name
            for name, value in [
                ("JIRA_URL", url),
                ("JIRA_TOKEN", token),
            ]
            if not value
        ]
        if not jql_override and not project:
            missing.append("JIRA_PROJECT (ou JIRA_JQL)")
        if missing:
            raise JiraConfigError(
                "Variables d'environnement manquantes : " + ", ".join(missing)
            )
        # Valeurs du MODÈLE .env.example laissées telles quelles (ex. .env recréé à partir du modèle
        # après une réinstallation) : on refuse clairement plutôt que d'interroger Jira avec une
        # configuration fausse (JIRA_EMAIL d'exemple = mode Jira Cloud par erreur, 0 ticket...).
        placeholders = [
            name for name, value in (("JIRA_URL", url), ("JIRA_TOKEN", token), ("JIRA_EMAIL", email or ""))
            if value and any(x in value for x in PLACEHOLDER_VALUES)
        ]
        if placeholders:
            raise JiraConfigError(
                "Le fichier .env contient encore des valeurs d'EXEMPLE (" + ", ".join(placeholders) + ") : "
                "remplacez-les par vos valeurs (laissez JIRA_EMAIL vide pour Jira Server / Data Center). "
                "Si vous aviez un .env complet avant une réinstallation, run.bat le restaure automatiquement "
                "depuis sa sauvegarde (%USERPROFILE%\\.jira-analytics\\.env) dès qu'elle existe."
            )
        return cls(
            url=url,
            project=project,
            token=token,
            email=email,
            timeout=timeout,
            verify_ssl=verify_ssl,
            page_size=page_size,
            max_workers=max_workers,
            jql_override=jql_override,
            app_name=app_name,
        )

    def build_jql(self, order_by: str = "created DESC") -> str:
        """
        Construit la clause JQL de récupération des tickets.

        Tri par défaut : création DÉCROISSANTE, pour qu'au-delà du nombre maximum de
        tickets ce soient les plus ANCIENS qui soient écartés (auparavant « created ASC »
        gardait les plus anciens et écartait les tickets récents). JiraClient.fetch_issues
        remet ensuite les tickets dans l'ordre chronologique.

        - Si `jql_override` (JIRA_JQL) est renseigné, il est utilisé tel quel
          (le tri ORDER BY n'est PAS ajouté automatiquement : incluez-le dans
          votre JQL si besoin, pour ne pas casser un filtre déjà trié).
        - Sinon, construit à partir de `project`, qui accepte un seul projet
          ("PROJ1") ou plusieurs séparés par des virgules ("PROJ1,PROJ2") pour
          un usage multi-projets/multi-équipes.
        """
        if self.jql_override:
            return self.jql_override

        project_keys = [p.strip() for p in self.project.split(",") if p.strip()]
        if len(project_keys) > 1:
            projects_clause = ", ".join(project_keys)
            return f"project in ({projects_clause}) ORDER BY {order_by}"
        return f"project={project_keys[0]} ORDER BY {order_by}"
