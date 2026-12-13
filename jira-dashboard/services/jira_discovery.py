"""Aides au paramétrage : statuts et types réellement rencontrés, recherche des
identifiants de champs (Sprint, Story Points, recherche par nom) via /rest/api/2/field.

Classe de base de services.jira_client.JiraClient."""

from __future__ import annotations

from typing import Any, Dict, List

from services.jira_errors import json_or_error


class FieldDiscoveryMixin:
    """Méthodes de détection de JiraClient."""

    def fetch_issue_all_fields(self, key: str) -> Dict[str, Any]:
        """
        UN ticket avec TOUS ses champs, leurs noms (expand=names) et son historique :
        diagnostic ponctuel (Administration > Inspecter un ticket), pour trouver dans quel
        champ se trouve une valeur quand le champ configuré ne la contient pas.
        """
        url = f"{self.config.url}/rest/api/2/issue/{key.strip()}"
        return self._get_with_retries(url, {"fields": "*all", "expand": "names,changelog"})

    @staticmethod
    def list_detected_statuses(issues: List[Dict[str, Any]]) -> List[str]:
        """Retourne la liste triée des statuts réellement rencontrés dans les
        tickets récupérés (utile pour la page Administration)."""
        statuses = set()
        for issue in issues:
            status = ((issue.get("fields") or {}).get("status") or {}).get("name")   # champs absents ou vides
            if status:
                statuses.add(status)
            for history in (issue.get("changelog") or {}).get("histories") or []:
                for item in history.get("items") or []:
                    if item.get("field") == "status":
                        if item.get("fromString"):
                            statuses.add(item["fromString"])
                        if item.get("toString"):
                            statuses.add(item["toString"])
        return sorted(statuses)

    # ------------------------------------------------------------------
    # Détection du champ Sprint
    # ------------------------------------------------------------------
    def list_candidate_sprint_fields(self) -> List[Dict[str, str]]:
        """
        Interroge /rest/api/2/field pour trouver le(s) champ(s) personnalisé(s)
        correspondant réellement au Sprint sur cette instance Jira.

        Chaque instance Jira attribue ses propres IDs de customfield : le
        défaut "customfield_10020" n'est qu'une convention Jira Cloud standard
        et peut très bien pointer vers un tout autre champ ailleurs (ex: une
        Version). Cette méthode identifie le(s) bon(s) candidat(s) par leur
        schéma technique (type "com.pyxis.greenhopper.jira:gh-sprint"), ce qui
        est plus fiable qu'un simple filtre sur le nom "Sprint".
        """
        url = f"{self.config.url}/rest/api/2/field"
        response = self.session.get(url, timeout=self.timeout)
        fields_list = json_or_error(response, "Liste des champs Jira")

        all_fields = fields_list
        candidates = []
        for field in all_fields:
            schema = field.get("schema") or {}
            custom_type = schema.get("custom", "")
            name = field.get("name", "")
            is_sprint_schema = "gh-sprint" in custom_type
            is_sprint_name = "sprint" in name.lower()
            if is_sprint_schema or is_sprint_name:
                candidates.append(
                    {
                        "id": field.get("id"),
                        "name": name,
                        "schema_custom": custom_type,
                        "certain": is_sprint_schema,  # True = détection fiable par schéma
                    }
                )
        # Les correspondances par schéma technique (fiables) en premier
        candidates.sort(key=lambda c: not c["certain"])
        return candidates

    def search_fields_by_name(self, query: str) -> List[Dict[str, Any]]:
        """
        Recherche générique de champs Jira par NOM (sous-chaîne, insensible à
        la casse) via /rest/api/2/field — pour retrouver l'identifiant
        technique (customfield_XXXXX) d'un champ dont on ne connaît que le
        nom affiché (ex: "Version souhaitée" pour la Roadmap). Les champs
        personnalisés sont listés en premier.
        """
        url = f"{self.config.url}/rest/api/2/field"
        response = self.session.get(url, timeout=self.timeout)
        fields_list = json_or_error(response, "Liste des champs Jira")

        needle = (query or "").strip().lower()
        results = []
        for field in fields_list:
            name = field.get("name", "")
            if needle and needle not in name.lower():
                continue
            schema = field.get("schema") or {}
            results.append(
                {
                    "id": field.get("id"),
                    "name": name,
                    "custom": bool(field.get("custom")),
                    "type": schema.get("type", ""),
                    "schema_custom": schema.get("custom", ""),
                }
            )
        results.sort(key=lambda r: (not r["custom"], r["name"].lower()))
        return results

    def list_candidate_story_points_fields(self) -> List[Dict[str, str]]:
        """
        Interroge /rest/api/2/field pour trouver le(s) champ(s) personnalisé(s)
        correspondant au Story Points sur cette instance Jira.

        Contrairement au champ Sprint (schéma technique distinctif
        "gh-sprint"), Story Points est un simple champ numérique SANS type
        technique dédié dans Jira (souvent un "float" générique, comme
        beaucoup d'autres champs numériques) : la détection se base donc
        uniquement sur le NOM du champ (ex: "Story Points", "Story point
        estimate"), moins fiable qu'une détection par schéma — à confirmer
        visuellement (nom affiché) avant de l'appliquer.
        """
        url = f"{self.config.url}/rest/api/2/field"
        response = self.session.get(url, timeout=self.timeout)
        fields_list = json_or_error(response, "Liste des champs Jira")

        all_fields = fields_list
        candidates = []
        for field in all_fields:
            name = field.get("name", "")
            if "story point" in name.lower():
                schema = field.get("schema") or {}
                candidates.append(
                    {
                        "id": field.get("id"),
                        "name": name,
                        "schema_custom": schema.get("custom", ""),
                    }
                )
        return candidates

    @staticmethod
    def list_detected_issue_types(issues: List[Dict[str, Any]]) -> List[str]:
        """Liste triée des types de tickets réellement rencontrés (page Tests / Xray,
        pour configurer issue_types). Méthode appelée par la page mais absente jusqu'ici."""
        types = set()
        for issue in issues:
            name = ((issue.get("fields") or {}).get("issuetype") or {}).get("name")
            if name:
                types.add(name)
        return sorted(types)
