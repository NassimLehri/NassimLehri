"""
services/roadmap.py
====================
Roadmap orientée Product Owner / Product Manager, basée sur les EPICS :
chaque Epic est positionnée dans le temps d'après son champ « version
souhaitée » (champ personnalisé posé sur l'Epic elle-même, configuré via
`epic_target_version_field` dans config/workflow.yaml) — à la différence de
la page Versions, organisée autour des fixVersions des tickets.

Positionnement d'une Epic sur la frise :
- FIN de barre = date de sortie de la version souhaitée (date définie sur
  la version dans Jira — voir JiraClient.fetch_project_versions — ou, à
  défaut/en surcharge, `roadmap_version_dates` dans workflow.yaml).
- DÉBUT de barre = démarrage RÉEL : premier passage en développement d'un
  ticket de l'Epic, à défaut la plus ancienne création d'un ticket lié, à
  défaut la création de l'Epic elle-même.

Aucune date n'est INVENTÉE : une Epic sans version souhaitée, ou dont la
version n'a aucune date de sortie connue, n'est pas dessinée sur la frise
mais reste listée à part (rien n'est silencieusement masqué). Le statut
affiché est volontairement factuel (pas de projection de date de fin, qui
supposerait de répartir la capacité de l'équipe entre Epics concurrentes) :
Terminée / Échéance dépassée / Dev non démarré / En cours.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from services.epics import compute_epic_summary
from services.jira_fields import now_local

DEFAULT_EPIC_TYPE_NAMES = ("epic", "épopée")

PLACEMENT_PLACED = "Placée"
PLACEMENT_NO_VERSION = "Sans version souhaitée"
PLACEMENT_NO_DATE = "Version sans date de sortie"

STATUS_COLORS = {
    "Terminée": "#2ca02c",
    "En cours": "#1F4E79",
    "Dev non démarré": "#7f7f7f",
    "Échéance dépassée": "#d62728",
}


def _version_names(raw: Any) -> List[str]:
    """
    Noms de version contenus dans la valeur brute d'un champ Jira, quel que
    soit son type : chaîne (liste déroulante / texte), objet {name|value}
    (sélecteur de version ou liste à choix unique), ou liste de ces types
    (sélecteur multi-versions).
    """
    if raw is None:
        return []
    if isinstance(raw, str):
        text = raw.strip()
        return [text] if text else []
    if isinstance(raw, dict):
        label = raw.get("name") or raw.get("value")
        return [str(label).strip()] if label and str(label).strip() else []
    if isinstance(raw, (list, tuple)):
        names: List[str] = []
        for item in raw:
            names.extend(_version_names(item))
        return names
    return []


def extract_epic_target_versions(
    issues: List[Dict[str, Any]],
    field_id: Optional[str],
    epic_type_names: Optional[Iterable[str]] = None,
) -> Dict[str, Dict[str, Any]]:
    """
    {clé_epic: {"summary": str, "versions": [noms]}} pour TOUTES les Epics
    présentes dans les tickets chargés (y compris celles dont le champ est
    vide : elles sont nécessaires pour lister celles « sans version
    souhaitée »). Une Epic est un ticket dont le type figure dans
    `epic_type_names` (défaut : Epic, Épopée — comparaison insensible à la
    casse), configurable via `epic_issue_types` dans workflow.yaml.
    """
    if not field_id:
        return {}

    accepted = {name.strip().lower() for name in (epic_type_names or DEFAULT_EPIC_TYPE_NAMES)}
    result: Dict[str, Dict[str, Any]] = {}
    for issue in issues:
        fields = issue.get("fields") or {}
        issue_type = ((fields.get("issuetype") or {}).get("name") or "").strip().lower()
        if issue_type not in accepted:
            continue
        key = issue.get("key")
        if not key:
            continue
        result[key] = {
            "summary": fields.get("summary") or key,
            "versions": _version_names(fields.get(field_id)),
        }
    return result


def _resolve_release_date(
    version_names: List[str],
    version_dates: Dict[str, Any],
    overrides: Dict[str, Any],
    cache: Optional[Dict[str, Optional[pd.Timestamp]]] = None,
) -> "tuple[Optional[pd.Timestamp], List[str]]":
    """
    (date la plus tardive parmi les versions datées, versions sans date).
    Si une Epic vise plusieurs versions, elle n'est terminée que lorsque
    la dernière l'est : on retient donc la date la PLUS TARDIVE.
    `overrides` (roadmap_version_dates de workflow.yaml) prime sur la date
    définie dans Jira.

    `cache` mémorise la date de chaque NOM de version : des centaines
    d'Epics ne visent que quelques versions, inutile de reparser la même
    date pour chacune (pd.to_datetime coûte ~0.5 ms par appel).
    """
    if cache is None:
        cache = {}

    def date_of(name: str) -> Optional[pd.Timestamp]:
        if name not in cache:
            raw = overrides.get(name)
            if raw is None:
                raw = (version_dates.get(name) or {}).get("releaseDate")
            parsed = pd.to_datetime(raw, errors="coerce") if raw else pd.NaT
            cache[name] = None if pd.isna(parsed) else pd.Timestamp(parsed)
        return cache[name]

    dates: List[pd.Timestamp] = []
    undated: List[str] = []
    for name in version_names:
        resolved = date_of(name)
        if resolved is None:
            undated.append(name)
        else:
            dates.append(resolved)
    return (max(dates) if dates else None), undated


def build_roadmap(
    df: pd.DataFrame,
    epic_info: Dict[str, Dict[str, Any]],
    config: Dict[str, Any],
    version_dates: Optional[Dict[str, Any]] = None,
    today: Optional[pd.Timestamp] = None,
) -> pd.DataFrame:
    """
    Une ligne par Epic, avec sa version souhaitée, sa date cible, ses bornes
    de barre, son avancement (Story Points, voir compute_epic_summary) et
    son statut factuel. Colonne "Placement" : Placée / Sans version
    souhaitée / Version sans date de sortie.

    Périmètre : les Epics ayant au moins un ticket lié dans `df` (donc
    respectant les filtres actifs), plus les Epics elles-mêmes présentes
    dans `df` (ex: une Epic sans enfant encore, mais planifiée).
    """
    columns = [
        "Epic", "Résumé", "Libellé", "Version souhaitée", "Date cible", "Début réel", "Début", "Fin (barre)",
        "Nb tickets", "SP total", "SP terminés", "Avancement (%)", "Statut", "Alerte",
        "Trimestre", "Placement",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    today = (today or now_local()).normalize()
    version_dates = version_dates or {}
    overrides = config.get("roadmap_version_dates") or {}

    summary = compute_epic_summary(df, config)
    summary_by_epic = summary.set_index("Epic").to_dict("index") if not summary.empty else {}

    # Bornes de démarrage par Epic, en UNE passe (pas de .loc en boucle).
    with_epic = df.dropna(subset=["Epic"]) if "Epic" in df.columns else df.iloc[0:0]
    dev_start_by_epic: Dict[str, Any] = {}
    created_by_epic: Dict[str, Any] = {}
    if not with_epic.empty:
        dev_start_by_epic = with_epic.groupby("Epic")["Date début dev retenue"].min().to_dict()
        created_by_epic = with_epic.groupby("Epic")["Date création"].min().to_dict()
    ticket_created = df.set_index("Ticket")["Date création"].to_dict()

    ticket_keys = set(df["Ticket"])
    candidate_keys = set(summary_by_epic) | (set(epic_info) & ticket_keys)
    # Une Epic elle-même annulée n'a pas sa place sur la roadmap.
    cancelled = set(config.get("cancelled_statuses") or [])
    status_by_key = df.set_index("Ticket")["Statut"].to_dict() if "Statut" in df.columns else {}
    candidate_keys = {k for k in candidate_keys if status_by_key.get(k) not in cancelled}
    # Une Epic connue de l'API mais sans aucun ticket lié ni présente dans
    # le périmètre filtré n'est pas retenue (elle serait hors filtres).

    date_cache: Dict[str, Optional[pd.Timestamp]] = {}
    rows = []
    for epic_key in sorted(candidate_keys):
        info = epic_info.get(epic_key, {})
        stats = summary_by_epic.get(epic_key, {})
        versions = info.get("versions", [])
        title = info.get("summary") or stats.get("Epic Résumé") or epic_key

        target, undated = _resolve_release_date(versions, version_dates, overrides, date_cache)

        # Début RÉEL de développement (None tant qu'aucun ticket de l'Epic
        # n'est passé en dev) — distinct du début de BARRE, qui peut
        # utiliser une date de repli pour pouvoir dessiner la frise.
        dev_start = dev_start_by_epic.get(epic_key)
        dev_start = None if dev_start is None or pd.isna(dev_start) else pd.Timestamp(dev_start)

        fallback_start = created_by_epic.get(epic_key)
        if fallback_start is None or pd.isna(fallback_start):
            fallback_start = ticket_created.get(epic_key)
        fallback_start = None if fallback_start is None or pd.isna(fallback_start) else pd.Timestamp(fallback_start)

        avancement = stats.get("Avancement (%)")
        if avancement is not None and pd.isna(avancement):
            avancement = None

        if not versions:
            placement = PLACEMENT_NO_VERSION
        elif target is None:
            placement = PLACEMENT_NO_DATE
        else:
            placement = PLACEMENT_PLACED

        started = dev_start is not None or bool(avancement)

        if avancement is not None and avancement >= 100:
            status = "Terminée"
        elif target is not None and target.normalize() < today:
            status = "Échéance dépassée"
        elif not started:
            status = "Dev non démarré"
        else:
            status = "En cours"

        # Début de barre : démarrage réel si connu ; pour une Epic dont le
        # dev n'a pas commencé et dont la cible est à venir, la barre
        # représente la fenêtre RESTANTE (aujourd'hui -> cible), plutôt
        # qu'une barre qui laisserait croire à du travail depuis la
        # création des tickets ; sinon repli sur la création.
        if dev_start is not None:
            start = dev_start
        elif not started and target is not None and target > today:
            start = today
        else:
            start = fallback_start

        alert = ""
        bar_start, bar_end = start, None
        if target is not None:
            if bar_start is None:
                bar_start = target - pd.Timedelta(days=7)
                alert = "Début inconnu (aucun ticket lié)"
            bar_end = max(target, bar_start + pd.Timedelta(days=1))
            if target < bar_start and not alert:
                alert = "Échéance antérieure au démarrage"

        quarter = f"{target.year} T{(target.month - 1) // 3 + 1}" if target is not None else None

        rows.append(
            {
                "Epic": epic_key,
                "Résumé": title,
                "Libellé": f"{epic_key} — {title}",
                "Version souhaitée": ", ".join(versions) if versions else None,
                "Date cible": target,
                "Début réel": dev_start,
                "Début": bar_start,
                "Fin (barre)": bar_end,
                "Nb tickets": int(stats.get("Nb tickets", 0) or 0),
                "SP total": stats.get("SP total"),
                "SP terminés": stats.get("SP terminés"),
                "Avancement (%)": avancement,
                "Statut": status,
                "Alerte": alert,
                "Trimestre": quarter,
                "Placement": placement,
            }
        )

    if not rows:
        return pd.DataFrame(columns=columns)

    result = pd.DataFrame(rows, columns=columns)
    placement_order = {PLACEMENT_PLACED: 0, PLACEMENT_NO_DATE: 1, PLACEMENT_NO_VERSION: 2}
    result["_ordre"] = result["Placement"].map(placement_order)
    result = result.sort_values(["_ordre", "Date cible", "Début", "Epic"]).drop(columns="_ordre")
    return result.reset_index(drop=True)


def _shorten(text: Any, limit: int = 70) -> str:
    """Tronque un libellé long (le texte complet reste disponible au survol)."""
    text = str(text)
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _percent_label(value: Any) -> str:
    return f"{value:.0f} %" if pd.notna(value) else "—"


def build_roadmap_by_version(placed: pd.DataFrame, today: Optional[pd.Timestamp] = None) -> pd.DataFrame:
    """
    Regroupe les Epics PLACÉES par valeur de « version souhaitée » : une
    ligne par version, avec le nombre d'Epics, l'avancement agrégé en Story
    Points (Epics de la version cumulées — repli sur la part d'Epics
    terminées si aucun Story Point n'est renseigné) et un statut factuel :
    Terminée si toutes les Epics le sont, Échéance dépassée si l'une d'elles
    l'est, Dev non démarré si aucune n'a démarré, sinon En cours.

    La barre va du plus ancien début d'Epic à la date de la version. Une
    Epic visant PLUSIEURS versions forme son propre groupe (valeur jointe,
    ex: « v2.0, v3.0 ») plutôt que d'être comptée dans chacune : pas de
    double comptage.
    """
    columns = [
        "Version souhaitée", "Date cible", "Trimestre", "Début", "Fin (barre)", "Nb epics",
        "Nb epics terminées", "SP total", "SP terminés", "Avancement (%)", "Statut", "Epics",
    ]
    if placed.empty:
        return pd.DataFrame(columns=columns)

    rows = []
    for version, group in placed.groupby("Version souhaitée", sort=False):
        statuses = set(group["Statut"])
        if statuses == {"Terminée"}:
            status = "Terminée"
        elif "Échéance dépassée" in statuses:
            status = "Échéance dépassée"
        elif statuses == {"Dev non démarré"}:
            status = "Dev non démarré"
        else:
            status = "En cours"

        nb = len(group)
        nb_done = int((group["Statut"] == "Terminée").sum())
        sp_total = float(group["SP total"].fillna(0).sum())
        sp_done = float(group["SP terminés"].fillna(0).sum())
        if sp_total > 0:
            avancement = round(sp_done / sp_total * 100, 1)
        else:
            avancement = round(nb_done / nb * 100, 1)

        keys = list(group["Epic"])
        shown = ", ".join(keys[:10]) + (f", … (+{len(keys) - 10})" if len(keys) > 10 else "")

        rows.append(
            {
                "Version souhaitée": version,
                "Date cible": group["Date cible"].max(),
                "Trimestre": group["Trimestre"].iloc[0],
                "Début": group["Début"].min(),
                "Fin (barre)": group["Fin (barre)"].max(),
                "Nb epics": nb,
                "Nb epics terminées": nb_done,
                "SP total": round(sp_total, 1),
                "SP terminés": round(sp_done, 1),
                "Avancement (%)": avancement,
                "Statut": status,
                "Epics": shown,
            }
        )

    result = pd.DataFrame(rows, columns=columns)
    return result.sort_values(["Date cible", "Version souhaitée"], kind="stable").reset_index(drop=True)


def _timeline_figure(
    data: pd.DataFrame,
    today: pd.Timestamp,
    hover_data: Dict[str, Any],
    row_height: int = 34,
) -> go.Figure:
    """
    Construction commune aux deux vues. `data` doit fournir : Début,
    Fin (barre), Étiquette (unique), Statut, Date cible, Version souhaitée.

    L'avancement est écrit dans l'ÉTIQUETTE de la ligne et non dans la
    barre : une barre étroite (Epic démarrée peu avant sa date cible) ne
    laisse aucune place à un texte lisible — il s'affichait tourné et
    écrasé sur des données réelles.
    """
    fig = px.timeline(
        data,
        x_start="Début",
        x_end="Fin (barre)",
        y="Étiquette",
        color="Statut",
        color_discrete_map=STATUS_COLORS,
        hover_data=hover_data,
    )
    fig.update_yaxes(autorange="reversed", title="", automargin=True, tickfont=dict(size=11))
    fig.update_xaxes(title="")

    fig.add_trace(
        go.Scatter(
            x=data["Date cible"],
            y=data["Étiquette"],
            mode="markers",
            marker=dict(symbol="diamond", size=11, color="black", line=dict(color="white", width=1)),
            name="Date de la version",
            hovertext=data["Version souhaitée"],
            hovertemplate="Version %{hovertext}<br>%{x|%d/%m/%Y}<extra></extra>",
        )
    )

    fig.add_shape(
        type="line", x0=today, x1=today, y0=0, y1=1, yref="paper",
        line=dict(color="#d62728", width=2, dash="dash"),
    )
    fig.add_annotation(
        x=today, y=1.0, yref="paper", text="Aujourd'hui", showarrow=False,
        yanchor="bottom", font=dict(color="#d62728"),
    )

    fig.update_layout(
        height=max(320, 90 + row_height * len(data)),
        # Marge haute : l'annotation « Aujourd'hui » ne doit pas passer sous
        # la barre d'outils Plotly (zoom, capture...) située en haut à droite.
        margin=dict(l=10, r=10, t=70, b=10),
        legend=dict(orientation="h", y=-0.08),
    )
    return fig


def build_roadmap_figure(
    placed: pd.DataFrame,
    today: Optional[pd.Timestamp] = None,
    show_titles: bool = True,
) -> go.Figure:
    """
    Frise PAR EPIC : une barre par Epic (démarrage réel -> date de la
    version souhaitée), colorée par statut, losange noir sur la date cible
    exacte, trait vertical « Aujourd'hui ». `placed` ne doit contenir que
    des lignes Placement == "Placée".

    Nom de ligne sur DEUX lignes (« clé · avancement » puis titre tronqué
    à 45 caractères) : sur une seule ligne, clé + titre + avancement
    occupaient 42 % de la largeur de la figure avec des titres réels
    (mesuré), au détriment de la frise elle-même. `show_titles=False`
    réduit le nom de ligne à « clé · avancement » pour donner un maximum de
    place à la frise ; le titre complet reste dans l'infobulle.
    """
    today = (today or now_local()).normalize()
    data = placed.copy()
    data["Avancement"] = data["Avancement (%)"].apply(_percent_label)
    if show_titles:
        data["Étiquette"] = [
            f"{epic} · {pct}<br>{_shorten(title, 45)}"
            for epic, title, pct in zip(data["Epic"], data["Résumé"], data["Avancement"])
        ]
    else:
        data["Étiquette"] = [f"{epic} · {pct}" for epic, pct in zip(data["Epic"], data["Avancement"])]
    return _timeline_figure(
        data,
        today,
        hover_data={
            "Résumé": True,
            "Version souhaitée": True,
            "Date cible": "|%d/%m/%Y",
            "Avancement": True,
            "Nb tickets": True,
            "Alerte": True,
            "Début": False,
            "Fin (barre)": False,
            "Étiquette": False,
        },
        row_height=42 if show_titles else 30,
    )


def build_version_roadmap_figure(by_version: pd.DataFrame, today: Optional[pd.Timestamp] = None) -> go.Figure:
    """
    Frise PAR VERSION SOUHAITÉE : une barre par version (du plus ancien
    début d'Epic à la date de la version), avancement agrégé sur les Epics
    de la version — voir build_roadmap_by_version.
    """
    today = (today or now_local()).normalize()
    data = by_version.copy()
    data["Avancement"] = data["Avancement (%)"].apply(_percent_label)
    data["Étiquette"] = [
        f"{_shorten(version, 40)} · {n} epic(s) · {pct}"
        for version, n, pct in zip(data["Version souhaitée"], data["Nb epics"], data["Avancement"])
    ]
    return _timeline_figure(
        data,
        today,
        hover_data={
            "Date cible": "|%d/%m/%Y",
            "Avancement": True,
            "Nb epics": True,
            "Nb epics terminées": True,
            "Epics": True,
            "Début": False,
            "Fin (barre)": False,
            "Étiquette": False,
        },
    )
