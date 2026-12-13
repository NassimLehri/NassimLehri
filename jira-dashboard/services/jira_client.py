"""
services/jira_client.py
=======================
Client HTTP minimal pour l'API REST Jira (v2), dédié à la récupération des
tickets d'un ou plusieurs projets Jira avec leur changelog (historique des transitions).

Sécurité : aucun token n'est jamais écrit en dur dans le code. Toutes les
valeurs sensibles proviennent exclusivement des variables d'environnement
(.env / st.secrets), chargées par app.py via python-dotenv.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Dict, List, Optional

import requests

from services.jira_config import JiraAPIError, JiraConfig, JiraConfigError, get_app_name  # noqa: F401  (réexport)
from services.jira_cloud import CloudFetchMixin
from services.jira_discovery import FieldDiscoveryMixin
from services.jira_errors import TRANSIENT_STATUSES, explain_response, json_or_error, retry_delay
from services.jira_fields import parse_jira_date


def sort_by_creation(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Ordre chronologique de création (la récupération se fait du plus récent au plus ancien,
    voir JiraConfig.build_jql) ; tri stable, tickets sans date en fin de liste."""
    def key(issue: Dict[str, Any]):
        created = parse_jira_date((issue.get("fields") or {}).get("created"))
        return (created is None, created.value if created is not None else 0)
    return sorted(issues, key=key)


class JiraClient(CloudFetchMixin, FieldDiscoveryMixin):
    """
    Client HTTP pour l'API REST Jira.

    Deux chemins distincts selon le type d'instance (détecté via la
    présence de JIRA_EMAIL — voir JiraConfig) :

    - Jira Cloud (config.email renseigné) : utilise le nouvel endpoint
      /rest/api/3/search/jql avec pagination par nextPageToken.
      L'ancien /rest/api/3/search (et /rest/api/2/search) a été
      DÉFINITIVEMENT SUPPRIMÉ par Atlassian (HTTP 410, changelog
      https://developer.atlassian.com/changelog/#CHANGE-2046). Sur ce
      nouvel endpoint, expand=changelog ne renvoie que les 10 dernières
      entrées d'historique par ticket (limitation confirmée par Atlassian,
      pas un bug de cette app) — insuffisant pour nos calculs de KPI qui
      ont besoin de l'historique COMPLET. L'historique complet est donc
      récupéré séparément via POST /rest/api/3/changelog/bulkfetch, puis
      fusionné dans chaque ticket pour préserver la même structure
      `issue["changelog"]["histories"]` utilisée partout ailleurs dans
      l'app (aucun autre fichier n'a besoin d'être modifié).

    - Jira Server / Data Center (pas de config.email) : continue d'utiliser
      /rest/api/2/search avec expand=changelog et pagination startAt/total
      — cette suppression d'API ne concerne QUE Jira Cloud, Server/Data
      Center n'est pas affecté.
    """

    SEARCH_PATH_LEGACY = "/rest/api/2/search"  # Jira Server / Data Center uniquement
    SEARCH_PATH_JQL = "/rest/api/3/search/jql"  # Jira Cloud (remplace /rest/api/3/search, supprimé)
    APPROX_COUNT_PATH = "/rest/api/3/search/approximate-count"
    CHANGELOG_BULKFETCH_PATH = "/rest/api/3/changelog/bulkfetch"
    CHANGELOG_BATCH_SIZE = 100  # tickets par appel bulkfetch changelog

    DEFAULT_PAGE_SIZE = 30  # pages plus petites = réponses plus rapides sur réseaux lents
    MAX_RETRIES = 3

    # Champs réellement utilisés par l'application. Demander uniquement ceux-ci
    # (plutôt que fields=*all) réduit fortement la taille des réponses et le
    # temps de traitement côté serveur Jira, ce qui limite les timeouts.
    DEFAULT_FIELDS = [
        "summary",
        "status",
        "issuetype",
        "subtasks",
        "priority",
        "assignee",
        "components",
        "fixVersions",
        "versions",
        "created",
        "resolutiondate",
        "issuelinks",
        "parent",
    ]

    def __init__(self, config: JiraConfig, timeout: Optional[int] = None):
        self.config = config
        self.timeout = timeout or config.timeout
        self.session = requests.Session()

        # Taille du pool de connexions HTTP explicitement dimensionnée pour
        # supporter la parallélisation (voir _fetch_issues_legacy et
        # _fetch_changelogs_bulk, qui utilisent jusqu'à config.max_workers
        # requêtes simultanées) — sans ceci, `requests` utilise une limite
        # PAR DÉFAUT de 10 connexions réutilisables par hôte : au-delà, une
        # nouvelle connexion TCP/TLS est recréée (et jetée après usage) pour
        # chaque requête excédentaire, ce qui ajoute un coût de handshake
        # invisible qui ressemble à de la lenteur "serveur" dans les mesures
        # de diagnostic, alors qu'il s'agit d'une limite côté client. Marge
        # de x2 par rapport à max_workers pour absorber une éventuelle
        # augmentation de ce paramètre sans recréer le client.
        pool_size = max(20, config.max_workers * 2)
        adapter = requests.adapters.HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        if config.email:
            # Jira Cloud : Basic Auth (email + API token)
            self.session.auth = (config.email, config.token)
        else:
            # Jira Server / Data Center : Bearer token (Personal Access Token)
            self.session.headers.update({"Authorization": f"Bearer {config.token}"})

        self.session.headers.update({"Accept": "application/json"})
        self.session.verify = config.verify_ssl

        # Chronométrage détaillé de la dernière récupération (par phase),
        # exposé pour diagnostic — voir _fetch_issues_cloud et
        # _fetch_issues_legacy. Permet de savoir OÙ le temps est réellement
        # passé (recherche des tickets vs récupération de l'historique)
        # plutôt que de deviner face à un temps total qui varie.
        self.last_fetch_timings: Dict[str, float] = {}

    # ------------------------------------------------------------------
    # Connexion
    # ------------------------------------------------------------------
    def test_connection(self) -> Dict[str, Any]:
        """Vérifie la connexion et retourne les infos du serveur Jira."""
        url = f"{self.config.url}/rest/api/2/myself"
        try:
            response = self.session.get(url, timeout=self.timeout)
        except requests.exceptions.Timeout as exc:
            raise JiraAPIError(
                f"Timeout après {self.timeout}s en contactant {url}. "
                "Le serveur Jira est peut-être lent ou inaccessible (VPN/proxy ?). "
                "Essayez d'augmenter JIRA_TIMEOUT dans votre .env."
            ) from exc
        except requests.exceptions.SSLError as exc:
            raise JiraAPIError(
                f"Erreur SSL en contactant {url}. Si votre instance utilise un "
                "certificat auto-signé (réseau d'entreprise), essayez JIRA_VERIFY_SSL=false "
                "dans votre .env (à vos risques)."
            ) from exc
        except requests.exceptions.ConnectionError as exc:
            raise JiraAPIError(
                f"Impossible de joindre {url}. Vérifiez votre connexion réseau/VPN et l'URL JIRA_URL."
            ) from exc

        return json_or_error(response, "Test de connexion")

    # ------------------------------------------------------------------
    # Récupération des tickets
    # ------------------------------------------------------------------
    def fetch_issues(
        self,
        max_results: int = 2000,
        fields: Optional[List[str]] = None,
        page_size: Optional[int] = None,
        progress_callback: Optional[Any] = None,
        max_workers: Optional[int] = None,
        jql: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Récupère tous les tickets du projet configuré, avec leur historique
        complet (changelog), en paginant automatiquement.

        `jql` (facultatif) remplace la requête du projet configuré : utilisé par le
        chargement incrémental (services/incremental.py) pour ne récupérer que les
        tickets modifiés récemment, avec le même traitement de l'historique.

        Le chemin utilisé dépend du type d'instance (voir docstring de la
        classe JiraClient) :
        - Jira Cloud (config.email renseigné) : nouvel endpoint
          /rest/api/3/search/jql (pagination par nextPageToken,
          nécessairement séquentielle) + récupération séparée de
          l'historique complet via /rest/api/3/changelog/bulkfetch.
        - Jira Server / Data Center (pas d'email) : ancien endpoint
          /rest/api/2/search avec expand=changelog et pagination
          startAt/total, inchangé — peut être parallélisé (max_workers).

        `progress_callback(nb_recuperes, total)` est appelé au fur et à
        mesure si fourni. Côté Cloud, `total` est une valeur APPROXIMATIVE
        (le nouvel endpoint ne fournit plus de total exact en pagination
        par token) ou, à défaut, égale au nombre déjà récupéré.
        """
        if self.config.email:
            issues = self._fetch_issues_cloud(max_results, fields, page_size, progress_callback, jql=jql)
        else:
            issues = self._fetch_issues_legacy(
                max_results, fields, page_size, progress_callback, max_workers, jql=jql
            )
        return sort_by_creation(issues)

    def _fetch_issues_legacy(
        self,
        max_results: int = 2000,
        fields: Optional[List[str]] = None,
        page_size: Optional[int] = None,
        progress_callback: Optional[Any] = None,
        max_workers: Optional[int] = None,
        jql: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Jira Server / Data Center : /rest/api/2/search avec expand=changelog
        et pagination startAt/total — comportement HISTORIQUE de cette
        classe, inchangé par la suppression de /rest/api/3/search côté
        Cloud (qui ne concerne pas Server/Data Center).

        Pour les gros volumes (ex: 2000 tickets), les pages au-delà de la
        première sont récupérées **en parallèle** (via un pool de threads,
        car ce sont des appels réseau I/O-bound) : avec `max_workers=4`, le
        temps total est divisé par ~4 par rapport à une récupération page
        par page strictement séquentielle. Mettre `max_workers=1` pour
        revenir à un chargement séquentiel classique.
        """
        url = f"{self.config.url}{self.SEARCH_PATH_LEGACY}"
        jql = jql or self.config.build_jql()
        page_size = page_size or self.config.page_size or self.DEFAULT_PAGE_SIZE
        max_workers = max_workers if max_workers is not None else max(1, self.config.max_workers)
        requested_fields = fields if fields is not None else self.DEFAULT_FIELDS
        fields_param = ",".join(requested_fields)
        t_start = time.time()

        # Durée RÉELLE de chaque requête HTTP individuelle (une valeur par
        # page effectivement récupérée), pour un diagnostic fiable — voir
        # la note ci-dessous sur pourquoi une simple division du temps
        # total du bloc parallèle par le nombre de pages serait fausse.
        page_durations: List[float] = []
        page_durations_lock = threading.Lock()

        def _fetch_page(start_at: int, size: int) -> Dict[str, Any]:
            params = {
                "jql": jql,
                "expand": "changelog",
                "startAt": start_at,
                "maxResults": size,
                "fields": fields_param,
            }
            t_page_start = time.time()
            result = self._get_with_retries(url, params)
            page_elapsed = time.time() - t_page_start
            with page_durations_lock:
                page_durations.append(page_elapsed)
            return result

        # 1ère page : synchrone, donne le total réel de tickets disponibles.
        t_first_page_start = time.time()
        first_size = min(page_size, max_results)
        first_payload = _fetch_page(0, first_size)
        t_first_page_elapsed = time.time() - t_first_page_start
        issues: List[Dict[str, Any]] = list(first_payload.get("issues", []))
        total = min(first_payload.get("total", len(issues)), max_results)

        if progress_callback:
            progress_callback(len(issues), total)

        if len(issues) >= total or len(issues) >= max_results or not issues:
            result = issues[:max_results]
            self.last_fetch_timings = {
                "total_s": round(time.time() - t_start, 1),
                "premiere_page_s": round(t_first_page_elapsed, 1),
                "nb_tickets": len(result),
                "nb_pages": 1,
                "page_size": page_size,
                "max_workers": max_workers,
            }
            return result

        remaining_starts = list(range(len(issues), total, page_size))
        t_remaining_start = time.time()

        if max_workers <= 1 or len(remaining_starts) <= 1:
            # Mode séquentiel (comportement d'origine)
            for start_at in remaining_starts:
                size = min(page_size, max_results - len(issues), total - start_at)
                if size <= 0:
                    break
                payload = _fetch_page(start_at, size)
                batch = payload.get("issues", [])
                issues.extend(batch)
                if progress_callback:
                    progress_callback(len(issues), total)
                if not batch:
                    break
        else:
            # Mode parallèle : chaque page restante est une requête indépendante
            from concurrent.futures import ThreadPoolExecutor, as_completed

            results_by_start: Dict[int, List[Dict[str, Any]]] = {}
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_start = {}
                for start_at in remaining_starts:
                    size = min(page_size, max_results - start_at, total - start_at)
                    if size <= 0:
                        continue
                    future = executor.submit(_fetch_page, start_at, size)
                    future_to_start[future] = start_at

                completed_count = 0
                for future in as_completed(future_to_start):
                    start_at = future_to_start[future]
                    payload = future.result()  # relance l'exception si la page a échoué
                    results_by_start[start_at] = payload.get("issues", [])
                    completed_count += 1
                    if progress_callback:
                        estimated = min(len(issues) + completed_count * page_size, total)
                        progress_callback(estimated, total)

            for start_at in sorted(results_by_start):
                issues.extend(results_by_start[start_at])

            if progress_callback:
                progress_callback(len(issues), total)

        t_remaining_elapsed = time.time() - t_remaining_start
        nb_pages = 1 + len(remaining_starts)
        result = issues[:max_results]

        # ⚠️ CORRECTIF IMPORTANT (bug de mesure corrigé) : le temps moyen
        # par page était auparavant déduit en divisant le temps total du
        # bloc parallèle par le nombre de pages — FAUX dès que
        # max_workers > 1, puisque cette division ne tient pas compte du
        # parallélisme (elle mélange "temps écoulé" et "temps réellement
        # passé par requête"). Avec ce calcul erroné, 8 requêtes en
        # parallèle donnaient l'impression trompeuse que chaque page ne
        # prenait qu'~1s, alors que la VRAIE durée par requête (mesurée
        # individuellement ci-dessus, page_durations) était en réalité
        # bien plus longue. Utilise maintenant les durées RÉELLEMENT
        # mesurées par requête, incluant min/max pour distinguer une
        # lenteur constante d'un ou deux pics isolés.
        all_durations = page_durations + [t_first_page_elapsed]
        temps_moyen_page = round(sum(all_durations) / len(all_durations), 2) if all_durations else None
        temps_min_page = round(min(all_durations), 2) if all_durations else None
        temps_max_page = round(max(all_durations), 2) if all_durations else None

        self.last_fetch_timings = {
            "total_s": round(time.time() - t_start, 1),
            "premiere_page_s": round(t_first_page_elapsed, 1),
            "pages_restantes_s": round(t_remaining_elapsed, 1),
            "nb_tickets": len(result),
            "nb_pages": nb_pages,
            "page_size": page_size,
            "max_workers": max_workers,
            "temps_moyen_par_page_s": temps_moyen_page,
            "temps_min_page_s": temps_min_page,
            "temps_max_page_s": temps_max_page,
        }
        return result

    def fetch_project_versions(self, project_key: str) -> List[Dict[str, Any]]:
        """
        Récupère la liste des versions (fixVersions) définies pour un
        projet, avec leurs dates — endpoint /rest/api/2/project/{key}/
        versions, STABLE et identique sur Jira Cloud et Server/Data Center
        (contrairement à l'endpoint de recherche, ce n'est pas concerné
        par la suppression documentée dans jira_client.py).

        Nécessaire car le champ fixVersions d'un TICKET ne contient QUE le
        nom/id de la version, jamais sa date de sortie — il faut interroger
        le PROJET séparément pour obtenir cette date.
        """
        url = f"{self.config.url}/rest/api/2/project/{project_key}/versions"
        response = self.session.get(url, timeout=self.timeout)
        if response.status_code == 404:
            # Projet inexistant ou inaccessible : pas fatal pour l'app dans
            # son ensemble (peut arriver avec un JQL personnalisé couvrant
            # des tickets dont le projet n'est plus valide) — retourne une
            # liste vide plutôt que de faire échouer tout le chargement.
            return []
        return json_or_error(response, f"Versions du projet {project_key}")

    def _get_with_retries(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Effectue un GET avec quelques tentatives en cas de timeout réseau."""
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = self.session.get(url, params=params, timeout=self.timeout)
            except requests.exceptions.Timeout as exc:
                last_exc = exc
                continue
            except requests.exceptions.SSLError as exc:
                raise JiraAPIError(
                    "Erreur SSL en contactant Jira. Si votre instance utilise un certificat "
                    "auto-signé, essayez JIRA_VERIFY_SSL=false dans votre .env (à vos risques)."
                ) from exc
            except requests.exceptions.ConnectionError as exc:
                last_exc = exc
                continue

            if response.status_code in TRANSIENT_STATUSES and attempt < self.MAX_RETRIES:
                time.sleep(retry_delay(response, attempt))   # surcharge passagère : nouvel essai
                continue
            return json_or_error(response, "Recherche de tickets")

        raise JiraAPIError(
            f"Timeout après {self.timeout}s (params startAt={params.get('startAt')}) et "
            f"{self.MAX_RETRIES} tentative(s). Le serveur Jira est peut-être lent, ou la page "
            "demandée est trop volumineuse. Essayez d'augmenter JIRA_TIMEOUT et/ou de réduire "
            "le nombre de tickets à récupérer."
        ) from last_exc

    def _post_with_retries(self, url: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Effectue un POST JSON avec quelques tentatives en cas de timeout réseau
        (utilisé par les nouveaux endpoints Cloud, qui attendent un corps JSON
        plutôt que des query params — cf. /search/jql et /changelog/bulkfetch)."""
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = self.session.post(url, json=body, timeout=self.timeout)
            except requests.exceptions.Timeout as exc:
                last_exc = exc
                continue
            except requests.exceptions.SSLError as exc:
                raise JiraAPIError(
                    "Erreur SSL en contactant Jira. Si votre instance utilise un certificat "
                    "auto-signé, essayez JIRA_VERIFY_SSL=false dans votre .env (à vos risques)."
                ) from exc
            except requests.exceptions.ConnectionError as exc:
                last_exc = exc
                continue

            if response.status_code == 410:
                raise JiraAPIError(
                    f"L'API Jira à {url} a répondu 410 (Gone) — endpoint supprimé par "
                    "Atlassian. Si vous voyez cette erreur, la migration vers le nouvel "
                    "endpoint n'a peut-être pas fonctionné comme prévu sur votre instance ; "
                    + explain_response(response, "Détail")
                )
            if response.status_code in TRANSIENT_STATUSES and attempt < self.MAX_RETRIES:
                time.sleep(retry_delay(response, attempt))   # surcharge passagère : nouvel essai
                continue
            return json_or_error(response, f"Requête Jira {url.split('/rest/', 1)[-1]}")

        raise JiraAPIError(
            f"Timeout après {self.timeout}s sur {url} et {self.MAX_RETRIES} tentative(s). "
            "Le serveur Jira est peut-être lent. Essayez d'augmenter JIRA_TIMEOUT et/ou de "
            "réduire le nombre de tickets à récupérer."
        ) from last_exc

    def search_by_jql(
        self,
        jql: str,
        fields: List[str],
        max_results: int = 5000,
    ) -> List[Dict[str, Any]]:
        """
        Recherche par JQL ARBITRAIRE (fourni par l'utilisateur, config/
        workflow.yaml → custom_ticket_queries), PAS le JQL du projet
        configuré (config.build_jql) — pour la page "Requêtes
        personnalisées" : compter des tickets correspondant à un critère
        propre à l'instance (ex: "type = Task AND labels = tech"), qui
        varie forcément d'un projet à l'autre et ne peut donc pas être
        deviné par l'app — l'utilisateur fournit sa propre requête.

        SANS changelog (contrairement à fetch_issues) : cette page compte
        et trace une évolution dans le temps à partir de Date création/
        fermeture/Type, pas de l'historique détaillé des statuts —
        inutile de payer le coût d'une récupération de changelog ici.

        Même dispatch Cloud/Server-DC que fetch_issues (voir sa
        docstring), avec les mêmes chemins et conventions de pagination.
        """
        if self.config.email:
            return self._search_by_jql_cloud(jql, fields, max_results)
        return self._search_by_jql_legacy(jql, fields, max_results)

    def _search_by_jql_legacy(
        self, jql: str, fields: List[str], max_results: int
    ) -> List[Dict[str, Any]]:
        url = f"{self.config.url}{self.SEARCH_PATH_LEGACY}"
        page_size = min(self.config.page_size or self.DEFAULT_PAGE_SIZE, max_results)
        fields_param = ",".join(fields)
        issues: List[Dict[str, Any]] = []
        start_at = 0

        while len(issues) < max_results:
            params = {
                "jql": jql,
                "fields": fields_param,
                "startAt": start_at,
                "maxResults": min(page_size, max_results - len(issues)),
            }
            response = self.session.get(url, params=params, timeout=self.timeout)
            payload = json_or_error(response, "Requête JQL personnalisée")
            batch = payload.get("issues", [])
            issues.extend(batch)
            total = payload.get("total", len(issues))
            start_at += len(batch)
            if not batch or start_at >= total:
                break
        return issues[:max_results]


# Noms réexportés : les imports existants « from services.jira_client import X » restent valides.
__all__ = [
    "JiraConfigError",
    "get_app_name",
]
