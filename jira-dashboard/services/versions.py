"""
services/versions.py
=====================
Agrégation des tickets par Version Jira (fixVersions) — vue "roadmap"
orientée Product Owner / Product Manager : avancement de livraison par
version plutôt que par sprint ou ticket individuel.

Une même Version étant potentiellement MULTI-VALUÉE sur un ticket (un
ticket peut viser plusieurs versions à la fois, colonne "Version" jointe
par ", " — voir services/metrics.py et services/filters.py), l'agrégation
"explose" chaque ticket multi-versions en une ligne par version
participante (même technique que services/programme.py pour Équipe) :
un ticket visant 2 versions compte dans l'avancement des DEUX versions.

Dates de sortie : le champ fixVersions d'un TICKET ne contient QUE le nom
de la version, jamais sa date de sortie — celle-ci vient d'un appel séparé
(JiraClient.fetch_project_versions, voir services/cache.py) et est passée
ici en paramètre optionnel `version_dates`, pas récupérée par ce module.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from services.metrics import split_multivalue
from services.metrics import exclude_cancelled
from services.jira_fields import now_local


def _explode_version(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "Version" not in df.columns:
        return df
    working = df.copy()
    working["Version"] = working["Version"].apply(
        lambda v: split_multivalue(v) if split_multivalue(v) else [v]
    )
    return working.explode("Version", ignore_index=True)


def compute_global_celerity_points_per_day(df: pd.DataFrame, config: Optional[Dict[str, Any]] = None) -> Optional[float]:
    """
    Célérité globale simple (Story Points terminés par jour ouvré),
    calculée sur TOUT le jeu de tickets filtré, depuis la première clôture
    observée jusqu'à aujourd'hui — sert de base pour projeter une date de
    fin probable par version.

    Volontairement distincte de la célérité par jour-développeur calculée
    sur la page Sprint (qui nécessite une saisie manuelle par sprint, pas
    disponible ici) : cette version globale reste calculable sans aucune
    saisie supplémentaire, au prix d'être moins précise (ne tient pas
    compte de l'effectif réel de l'équipe).
    """
    if df.empty or "Date fermeture" not in df.columns or "Story Points" not in df.columns:
        return None

    closed = df.dropna(subset=["Date fermeture"])
    if config is not None:
        # Terminés seulement (closing_statuses) : un ticket annulé a parfois une date de résolution.
        closed = closed[closed["Statut"].isin(set(config.get("closing_statuses") or []))]
    if closed.empty:
        return None

    sp_termine = float(closed["Story Points"].fillna(0).sum())
    if sp_termine <= 0:
        return None

    first_close = pd.to_datetime(closed["Date fermeture"]).min()
    jours_ouvres = len(pd.bdate_range(first_close.normalize(), now_local().normalize()))
    if jours_ouvres <= 0:
        return None

    return round(sp_termine / jours_ouvres, 3)


def latest_team_size(manual_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
    """Effectif (nb_developpeurs) du sprint le plus récent (numéro le plus élevé) où il est saisi."""
    import re

    best = None
    for name, record in (manual_data or {}).items():
        nb = (record or {}).get("nb_developpeurs")
        m = re.search(r"(\d+)\s*$", str(name))
        if nb and m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), float(nb))
    return best[1] if best else None


def compute_team_throughput_per_business_day(
    celerite_points_par_jour_dev: Optional[float], effectif: Optional[float]
) -> Optional[float]:
    """Débit d'équipe (SP / jour ouvré) = célérité par jour-développeur × nombre de développeurs."""
    if not celerite_points_par_jour_dev or not effectif or celerite_points_par_jour_dev <= 0 or effectif <= 0:
        return None
    return round(float(celerite_points_par_jour_dev) * float(effectif), 3)


def _estimate_completion_date(
    sp_restant: Optional[float], celerite_points_jour: Optional[float]
) -> Optional[pd.Timestamp]:
    """
    Date de complétion estimée = aujourd'hui + (reste à faire ÷ célérité),
    convertie en jours calendaires (célérité exprimée en jours OUVRÉS,
    donc *7/5 pour repasser en calendaire — cohérent avec
    compute_business_days utilisé ailleurs dans l'app).
    """
    if not celerite_points_jour or celerite_points_jour <= 0:
        return None
    if sp_restant is None or sp_restant <= 0:
        return now_local().normalize()

    jours_ouvres_necessaires = sp_restant / celerite_points_jour
    jours_calendaires = jours_ouvres_necessaires * 7 / 5
    return now_local().normalize() + pd.Timedelta(days=jours_calendaires)


def compute_version_summary(
    df: pd.DataFrame,
    config: Dict[str, Any],
    version_dates: Optional[Dict[str, Any]] = None,
    celerite_points_par_jour_ouvre: Optional[float] = None,
) -> pd.DataFrame:
    """
    `celerite_points_par_jour_ouvre` : débit de l'équipe en Story Points par jour OUVRÉ à utiliser pour
    la date estimée (typiquement célérité par jour-développeur × effectif prévu, voir
    compute_team_throughput_per_business_day) ; à défaut, repli sur la célérité globale simple.

    Indicateurs clés par version : nombre de tickets, Story Points totaux
    et terminés, % d'avancement, statut dominant, date de sortie prévue
    (Jira), date de complétion estimée (célérité historique), et statut de
    délai résultant (En avance / Dans les temps / En retard / Inconnu).

    `version_dates` : {nom_version: {"releaseDate": "YYYY-MM-DD" | None,
    "released": bool}}, tel que renvoyé par
    services.cache.get_cached_version_dates(). Si non fourni (ou vide),
    les colonnes de date restent vides plutôt que de deviner.

    % d'avancement calculé sur les Story Points quand ils sont
    disponibles (reflète mieux "combien de travail est fait" qu'un simple
    comptage de tickets) ; repli sur un comptage de tickets sinon — même
    logique que services/epics.py, pour rester cohérent dans l'app.
    """
    columns = [
        "Version",
        "Nb tickets",
        "Nb tickets terminés",
        "SP total",
        "SP terminés",
        "Avancement (%)",
        "Statut dominant",
        "Date de sortie prévue",
        "Date estimée (célérité)",
        "Statut délai",
    ]
    if df.empty or "Version" not in df.columns:
        return pd.DataFrame(columns=columns)

    # Tickets annulés hors périmètre : sinon une version n'atteint jamais 100 % et sa date estimée
    # inclut du travail qui ne sera jamais fait.
    with_version = exclude_cancelled(df, config).dropna(subset=["Version"])
    with_version = with_version[with_version["Version"].astype(str).str.strip() != ""]
    if with_version.empty:
        return pd.DataFrame(columns=columns)

    exploded = _explode_version(with_version)
    closing_statuses = set(config.get("closing_statuses", []))
    has_sp = "Story Points" in exploded.columns
    version_dates = version_dates or {}
    celerite = celerite_points_par_jour_ouvre or compute_global_celerity_points_per_day(df, config)

    rows = []
    for version, group in exploded.groupby("Version"):
        is_closed = group["Statut"].isin(closing_statuses)

        sp_total = float(group["Story Points"].fillna(0).sum()) if has_sp else None
        sp_termine = float(group.loc[is_closed, "Story Points"].fillna(0).sum()) if has_sp else None

        if sp_total and sp_total > 0:
            avancement = round((sp_termine / sp_total) * 100, 1)
        else:
            avancement = round((is_closed.sum() / len(group)) * 100, 1) if len(group) else None

        statut_dominant = group["Statut"].mode()
        statut_dominant = statut_dominant.iloc[0] if not statut_dominant.empty else None

        # --- Date de sortie prévue (Jira) ---
        version_info = version_dates.get(version, {})
        date_sortie_raw = version_info.get("releaseDate")
        date_sortie = pd.to_datetime(date_sortie_raw) if date_sortie_raw else pd.NaT

        # --- Date de complétion estimée (célérité globale) ---
        sp_restant = (sp_total - sp_termine) if (sp_total is not None and sp_termine is not None) else None
        date_estimee = _estimate_completion_date(sp_restant, celerite)

        # --- Statut délai : compare les deux quand les deux sont connues ---
        statut_delai = "Inconnu"
        if avancement is not None and avancement >= 100:
            statut_delai = "Terminée"
        elif pd.notna(date_sortie) and date_estimee is not None:
            if date_estimee <= date_sortie:
                statut_delai = "Dans les temps"
            else:
                statut_delai = "En retard"
        elif pd.notna(date_sortie) and now_local() > date_sortie:
            statut_delai = "En retard"

        rows.append(
            {
                "Version": version,
                "Nb tickets": len(group),
                "Nb tickets terminés": int(is_closed.sum()),
                "SP total": round(sp_total, 1) if sp_total is not None else None,
                "SP terminés": round(sp_termine, 1) if sp_termine is not None else None,
                "Avancement (%)": avancement,
                "Statut dominant": statut_dominant,
                "Date de sortie prévue": date_sortie,
                "Date estimée (célérité)": date_estimee,
                "Statut délai": statut_delai,
            }
        )

    return pd.DataFrame(rows, columns=columns).sort_values("Avancement (%)").reset_index(drop=True)


def compute_version_burnup(
    df: pd.DataFrame, version_name: str, config: Optional[Dict[str, Any]] = None
) -> "tuple[pd.DataFrame, Optional[float]]":
    """
    Courbe de progression (burnup) pour UNE version donnée : Story Points
    TERMINÉS cumulés au fil du temps.

    Retourne (dataframe des points de la courbe, SP total ACTUEL de la
    version — pour tracer une ligne de référence horizontale).

    ⚠️ Limite assumée : le SP total actuel est utilisé comme référence
    constante sur toute la période, alors qu'en réalité le périmètre d'une
    version peut évoluer dans le temps (tickets ajoutés/retirés après
    coup) — cette app ne trace pas l'historique des changements de
    fixVersion (nécessiterait de suivre ce champ spécifique dans le
    changelog, non fait actuellement). La courbe de progression
    (tickets terminés) reste fiable ; seule la ligne de référence
    "scope total" doit être lue comme "le scope ACTUEL", pas "le scope à
    chaque instant passé".
    """
    columns = ["Date", "SP terminés cumulés"]
    if df.empty or "Version" not in df.columns:
        return pd.DataFrame(columns=columns), None

    if config is not None:
        df = exclude_cancelled(df, config)
    mask = df["Version"].apply(lambda v: version_name in split_multivalue(v))
    version_df = df[mask]
    if version_df.empty:
        return pd.DataFrame(columns=columns), None

    has_sp = "Story Points" in version_df.columns
    sp_total = float(version_df["Story Points"].fillna(0).sum()) if has_sp else None

    if "Date fermeture" not in version_df.columns or not has_sp:
        return pd.DataFrame(columns=columns), sp_total

    closed = version_df.dropna(subset=["Date fermeture"])
    if config is not None:
        closed = closed[closed["Statut"].isin(set(config.get("closing_statuses") or []))]
    closed = closed.copy()
    if closed.empty:
        return pd.DataFrame(columns=columns), sp_total

    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"]).dt.normalize()
    closed = closed.sort_values("Date fermeture")

    daily = closed.groupby("Date fermeture")["Story Points"].sum().cumsum()
    result = daily.reset_index()
    result.columns = columns

    return result, sp_total
