"""Chemin Jira CLOUD du client : recherche /rest/api/3/search/jql (pagination par
nextPageToken) et récupération de l'historique COMPLET via changelog/bulkfetch.

Classe de base de services.jira_client.JiraClient (elle utilise self.config,
self.session, self.timeout et les constantes de chemins de JiraClient)."""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional

from services.errors import report
from services.jira_config import JiraAPIError


class CloudFetchMixin:
    """Méthodes Jira Cloud de JiraClient."""

    def _fetch_issues_cloud(
        self,
        max_results: int,
        fields: Optional[List[str]],
        page_size: Optional[int],
        progress_callback: Optional[Any],
        jql: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Jira Cloud : POST /rest/api/3/search/jql avec pagination par
        nextPageToken — NÉCESSAIREMENT séquentielle (contrairement à
        l'ancienne pagination par startAt, le token de la page N n'est
        connu qu'après avoir reçu la page N-1, donc impossible de calculer
        tous les offsets à l'avance pour paralléliser). C'est une
        contrainte du nouvel API Atlassian, pas un choix de conception de
        cette app — voir docstring de la classe.

        expand=changelog n'est PAS utilisé ici (limité aux 10 dernières
        entrées d'historique sur ce nouvel endpoint, confirmé par
        Atlassian) : l'historique complet est récupéré séparément par
        _fetch_changelogs_bulk() une fois tous les tickets identifiés.
        """
        url = f"{self.config.url}{self.SEARCH_PATH_JQL}"
        jql = jql or self.config.build_jql()
        # maxResults est plafonné à 100 par page sur ce nouvel endpoint.
        page_size = min(page_size or self.config.page_size or self.DEFAULT_PAGE_SIZE, 100)
        requested_fields = fields if fields is not None else self.DEFAULT_FIELDS

        # Nombre approximatif de résultats, en best-effort, pour une barre
        # de progression avec pourcentage. Le nouvel endpoint de recherche
        # ne fournit plus de total exact en pagination par token ; si cet
        # appel échoue pour une raison quelconque, on continue sans total
        # plutôt que de bloquer tout le chargement pour ça.
        approx_total: Optional[int] = None
        try:
            approx_url = f"{self.config.url}{self.APPROX_COUNT_PATH}"
            approx_response = self.session.post(
                approx_url, json={"jql": jql}, timeout=self.timeout
            )
            if approx_response.status_code == 200:
                approx_total = approx_response.json().get("count")
        except Exception as exc:
            report("Comptage approximatif des tickets (barre de progression)", exc, logging.DEBUG)
            # Best-effort volontairement large (pas seulement
            # requests.exceptions.RequestException) : cet appel n'est
            # qu'une aide pour l'affichage d'une barre de progression,
            # AUCUNE raison de le laisser bloquer le chargement réel des
            # tickets, quelle que soit la nature de l'erreur rencontrée
            # (réseau, JSON invalide, endpoint expérimental indisponible
            # sur cette instance...).

        issues: List[Dict[str, Any]] = []
        next_page_token: Optional[str] = None
        t_search_start = time.time()

        while len(issues) < max_results:
            body: Dict[str, Any] = {
                "jql": jql,
                "fields": requested_fields,
                "maxResults": min(page_size, max_results - len(issues)),
            }
            if next_page_token:
                body["nextPageToken"] = next_page_token

            payload = self._post_with_retries(url, body)
            batch = payload.get("issues", [])
            issues.extend(batch)

            if progress_callback:
                progress_callback(len(issues), approx_total or len(issues))

            next_page_token = payload.get("nextPageToken")
            is_last = payload.get("isLast", not next_page_token)
            if not batch or is_last or not next_page_token:
                break

        issues = issues[:max_results]
        t_search_elapsed = time.time() - t_search_start

        t_changelog_start = time.time()
        self._fetch_changelogs_bulk(issues, progress_callback, approx_total)
        t_changelog_elapsed = time.time() - t_changelog_start

        self.last_fetch_timings = {
            "recherche_tickets_s": round(t_search_elapsed, 1),
            "recuperation_historique_s": round(t_changelog_elapsed, 1),
            "total_s": round(t_search_elapsed + t_changelog_elapsed, 1),
            "nb_tickets": len(issues),
        }

        return issues

    def _merge_changelog_entries(
        self,
        change_logs: List[Dict[str, Any]],
        by_id: Dict[str, Dict[str, Any]],
        by_key: Dict[str, Dict[str, Any]],
    ) -> None:
        """
        Fusionne une liste d'entrées "issueChangeLogs" (un ou plusieurs
        lots) dans les tickets correspondants — extrait de
        _fetch_changelogs_bulk() pour être appelable après chaque lot
        récupéré en parallèle, sans dupliquer la logique de correspondance
        id/clé ni le nom des champs (défensif sur changeHistories vs
        histories, voir la docstring de _fetch_changelogs_bulk).
        """
        for entry in change_logs:
            target_issue = None
            entry_id = entry.get("issueId") or entry.get("id")
            entry_key = entry.get("issueKey") or entry.get("key")
            if entry_id and str(entry_id) in by_id:
                target_issue = by_id[str(entry_id)]
            elif entry_key and str(entry_key) in by_key:
                target_issue = by_key[str(entry_key)]
            if target_issue is None:
                continue

            histories = entry.get("changeHistories") or entry.get("histories") or []
            target_issue["changelog"]["histories"].extend(histories)

    def _fetch_one_changelog_batch(self, url: str, batch: List[str]) -> List[Dict[str, Any]]:
        """
        Récupère TOUT le changelog d'UN SEUL lot (avec sa propre pagination
        interne par nextPageToken si le volume du lot le nécessite), sans
        toucher à un état partagé entre threads — se contente de RETOURNER
        la liste des entrées récupérées ; la fusion dans les tickets se
        fait ensuite dans le thread appelant (_merge_changelog_entries),
        pour éviter toute mutation concurrente des dictionnaires de
        correspondance by_id/by_key depuis plusieurs threads à la fois.
        """
        collected: List[Dict[str, Any]] = []
        next_page_token: Optional[str] = None
        while True:
            body: Dict[str, Any] = {"issueIdsOrKeys": batch, "maxResults": 1000}
            if next_page_token:
                body["nextPageToken"] = next_page_token

            payload = self._post_with_retries(url, body)
            change_logs = payload.get("issueChangeLogs")
            if change_logs is None:
                raise JiraAPIError(
                    "Réponse inattendue de /rest/api/3/changelog/bulkfetch : la clé "
                    "'issueChangeLogs' est absente. Le format de cette API a peut-être "
                    "changé depuis l'écriture de ce code — merci de signaler ce message "
                    "pour investigation, l'historique des tickets ne peut pas être "
                    "reconstitué correctement sans ça."
                )
            collected.extend(change_logs)

            next_page_token = payload.get("nextPageToken")
            if not next_page_token:
                break

        return collected

    def _fetch_changelogs_bulk(
        self,
        issues: List[Dict[str, Any]],
        progress_callback: Optional[Any] = None,
        approx_total: Optional[int] = None,
        max_workers: Optional[int] = None,
    ) -> None:
        """
        Récupère l'historique COMPLET (changelog) pour une liste de tickets
        Jira Cloud via POST /rest/api/3/changelog/bulkfetch, par lots de
        CHANGELOG_BATCH_SIZE, et fusionne le résultat dans chaque ticket
        (`issue["changelog"]["histories"]`) — même structure que l'ancien
        expand=changelog, pour que tout le reste de l'app
        (get_status_transitions, etc.) continue de fonctionner sans
        modification.

        Contrairement à la pagination des tickets eux-mêmes
        (nécessairement séquentielle sur ce nouvel API, voir
        _fetch_issues_cloud), CHAQUE LOT de changelog est une requête
        INDÉPENDANTE des autres (aucun jeton de page partagé entre lots) —
        récupérés EN PARALLÈLE via un pool de threads, comme la
        pagination côté Server/Data Center. Les lots portent sur des clés
        de tickets DISJOINTES (aucun chevauchement entre lots), donc
        aucune mutation concurrente d'un même dictionnaire de ticket n'est
        possible : chaque thread ne fait que RETOURNER sa liste d'entrées
        (_fetch_one_changelog_batch), la fusion elle-même
        (_merge_changelog_entries) s'exécute uniquement dans le thread
        appelant, au fur et à mesure que chaque lot se termine.

        ⚠️ Défensif sur le nom exact des champs de la réponse
        (changeHistories vs histories, issueId vs id...) : la
        documentation Atlassian disponible au moment de l'écriture de ce
        code ne détaillait pas exhaustivement le schéma exact de cette
        réponse. Si le format ne correspond à AUCUNE des clés attendues,
        une erreur explicite est levée plutôt que de fusionner
        silencieusement des changelogs vides, ce qui fausserait tous les
        calculs de KPI sans qu'on s'en rende compte.
        """
        if not issues:
            return

        url = f"{self.config.url}{self.CHANGELOG_BULKFETCH_PATH}"
        by_id: Dict[str, Dict[str, Any]] = {}
        by_key: Dict[str, Dict[str, Any]] = {}
        for issue in issues:
            issue["changelog"] = {"histories": []}
            if issue.get("id"):
                by_id[str(issue["id"])] = issue
            if issue.get("key"):
                by_key[str(issue["key"])] = issue

        issue_keys = [issue["key"] for issue in issues if issue.get("key")]
        batches = [
            issue_keys[i : i + self.CHANGELOG_BATCH_SIZE]
            for i in range(0, len(issue_keys), self.CHANGELOG_BATCH_SIZE)
        ]

        max_workers = max_workers if max_workers is not None else max(1, self.config.max_workers)
        fetched_count = 0

        if max_workers <= 1 or len(batches) <= 1:
            # Pas de bénéfice à paralléliser un seul lot (ou si
            # explicitement désactivé) — évite l'overhead du pool de
            # threads pour rien.
            for batch in batches:
                change_logs = self._fetch_one_changelog_batch(url, batch)
                self._merge_changelog_entries(change_logs, by_id, by_key)
                fetched_count += len(batch)
                if progress_callback:
                    progress_callback(fetched_count, approx_total or len(issue_keys))
        else:
            from concurrent.futures import ThreadPoolExecutor, as_completed

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_batch = {
                    executor.submit(self._fetch_one_changelog_batch, url, batch): batch
                    for batch in batches
                }
                for future in as_completed(future_to_batch):
                    batch = future_to_batch[future]
                    change_logs = future.result()  # relance l'exception si le lot a échoué
                    self._merge_changelog_entries(change_logs, by_id, by_key)
                    fetched_count += len(batch)
                    if progress_callback:
                        progress_callback(fetched_count, approx_total or len(issue_keys))

    def _search_by_jql_cloud(
        self, jql: str, fields: List[str], max_results: int
    ) -> List[Dict[str, Any]]:
        url = f"{self.config.url}{self.SEARCH_PATH_JQL}"
        page_size = min(self.config.page_size or self.DEFAULT_PAGE_SIZE, 100)
        issues: List[Dict[str, Any]] = []
        next_page_token: Optional[str] = None

        while len(issues) < max_results:
            body: Dict[str, Any] = {
                "jql": jql,
                "fields": fields,
                "maxResults": min(page_size, max_results - len(issues)),
            }
            if next_page_token:
                body["nextPageToken"] = next_page_token
            payload = self._post_with_retries(url, body)
            batch = payload.get("issues", [])
            issues.extend(batch)
            next_page_token = payload.get("nextPageToken")
            is_last = payload.get("isLast", not next_page_token)
            if not batch or is_last or not next_page_token:
                break
        return issues[:max_results]
