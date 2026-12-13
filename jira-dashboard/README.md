# Jira Analytics

Application Streamlit multi-pages de suivi de performance et d'indicateurs
DORA pour un ou plusieurs projets Jira. Générique et configurable pour
n'importe quel projet/équipe (nom d'application, workflow, statuts, JQL —
rien n'est en dur dans le code) ; le nom "Jira Analytics" est personnalisable
via `JIRA_APP_NAME`.

## Navigation

Le menu de gauche est groupé par usage en 5 sections (défini dans `services/navigation.py`, toujours
déplié) :

- **Suivi** : Accueil (chargement des données, l'essentiel des 30 derniers jours selon les filtres,
  raccourcis vers les parcours), Comité
  mensuel (parcours guidé : mois et périmètre, chiffres vs mois précédent, cas à expliquer, commentaires,
  chiffres figés et PDF),
  Dashboard, Sprint, Versions (releases) (date de sortie prévue vs estimée, burnup), Roadmap (Epics sur
  une frise temporelle)
- **Qualité** : Tests / Xray (anomalies, délais de correction, couverture de test), DORA
- **Analyse** : Flux, Prévisions, Tickets, Epics, Dépendances & Risques (tickets qui bloquent le plus de
  travail en aval), Requêtes personnalisées (compteur et évolution d'un sous-ensemble JQL)
- **Équipe** : Programme (comparatif multi-projets), Maturité (auto-évaluation)
- **Aide & réglages** : Guide des indicateurs, Administration

Les pages inutiles pour votre équipe se masquent avec la clé `hidden_pages` de `config/workflow.yaml`
(ex. `hidden_pages: [Maturité, Programme]`) ; Accueil, Guide et Administration restent toujours visibles.

Les pages longues utilisent des onglets (`st.tabs`) plutôt qu'un long défilement : Flux (3 familles —
vue d'ensemble, prévisibilité, diagnostic — puis 12 analyses, dont la VSM), Tests / Xray (4 onglets, ouverture sur
« Détail anomalies ») et Administration (Configuration, Vérifier les données, Connexion & performance,
Utilisation).

Chaque page s'ouvre directement par son adresse (favori, lien partagé, ex. `…/Flux?onglet=aging`) : le
dernier chargement enregistré est rouvert sans appel à Jira, et le paramètre `onglet` ouvre l'onglet voulu.
Les filtres de la barre latérale sont aussi dans l'adresse (`projet`, `equipe`, `type`, `sprint`, `version`,
`composant`, `assigne`, `priorite`, `severite`, `statut`, une valeur par paramètre répété ; période `du` /
`au` au format AAAA-MM-JJ ; `types_exclus=inclus` pour inclure les types exclus) : copier l'adresse partage
la vue exacte. En haut de chaque page, la date des données et un bouton « Mettre à jour ».

## Fonctionnalités

- Connexion sécurisée à Jira (variables d'environnement uniquement).
- Récupération des tickets avec `expand=changelog`.
- Reconstitution de l'historique complet des transitions de statut.
- Calcul des KPI : Lead Time, Cycle Time, Temps Analyse, Temps Analyse
  Technique, Temps Développement, Temps Tests, Temps Attente Info, Temps
  de Réaction (délai création → démarrage réel du travail).
- 4 indicateurs DORA : Deployment Frequency, Lead Time for Change, MTTR,
  Change Failure Rate.
- Analyse de flux (Kanban/Lean) : prévisibilité (Cycle Time & percentiles),
  carte de contrôle statistique (SPC), classe de service (Cycle Time par
  priorité), diagramme de flux cumulé + WIP, aging WIP (avec repères de
  percentiles historiques), temps moyen par statut réel (goulots
  d'étranglement), efficacité de flux (avec tendance), débit (avec moyenne
  mobile) et **bilan du backlog rapproché** (stock début + créés + réouverts − livrés − annulés
  = stock fin, chaque période ; annulés toutes dates de création confondues, et part des créés
  annulés dans la période ; en tickets ou en Story Points avec ré-estimations et part du stock
  estimé ; contrôle avec les statuts actuels — repris par environnement dans Tests / Xray ›
  Détail anomalies), **Flow Distribution** (mix du travail terminé par type dans le
  temps, concept Flow Framework) — granularité Jour/Semaine/Mois/
  Trimestre/Semestre/Année.
- Prévisions Monte Carlo : combien de tickets probablement terminés d'ici
  une date, ou combien de temps pour terminer N tickets restants — basé
  sur le débit historique réel, sans estimation manuelle.
- Tests / Qualité / Xray : anomalies liées par ticket (via les liens Jira/
  Xray, plusieurs libellés exacts possibles simultanément), densité de
  défauts, régressions post-livraison avec **taux de fuite de défauts
  formalisé**, analyse détaillée des anomalies (nombre par période avec
  séparation par sévérité, distribution des temps — Cycle Time, Temps de
  Réaction, Analyse, Développement...), **couverture de test par
  US/Task** (via les liens Xray "Tests"), **taux de réussite des Test
  Executions** (configurable), détails Xray (Test / Test Execution / Test
  Plan). Temps de **Recette/UAT** distinct des tests techniques
  (optionnel, `en_recette` dans workflow.yaml).
- Rapport de Sprint : committed vs completed (Story Points engagés/ajoutés
  en cours de route, sous-tâches exclues), burndown, spillover (tickets
  non terminés), anomalies pendant le sprint, prévisibilité (percentiles
  Cycle Time), velocity au fil des sprints clôturés uniquement, assistant
  rétro (tickets dépassant le rythme habituel), **tickets ré-estimés
  plusieurs fois pendant le développement**.
- Vue Programme : agrégation des indicateurs clés à travers plusieurs
  projets/équipes Jira (comparatif, tendance de débit, anomalies par
  projet) — pertinent en configuration multi-projets.
- Auto-évaluation de maturité Agile/Kanban/Lean : radar chart sur 8
  dimensions notées de 1 à 5, historique persistant pour suivre
  l'évolution dans le temps (pas d'IA générative, questionnaire structuré
  rempli par l'équipe).
- Dashboard : résumé exécutif (KPIs, répartitions, Story Points vs
  Développement, Flow Time, Top 20 tickets les plus longs).
- Tableaux de bord interactifs (Plotly), filtres en cascade (Type, Sprint,
  Version, Composant, Assigné, Priorité, Statut — chaque filtre ne propose
  que les valeurs encore pertinentes compte tenu des filtres précédents),
  exports Excel/CSV.
- Page d'administration : test de connexion, statuts détectés, configuration
  du workflow, détection automatique des champs Sprint et Story Points,
  diagnostic en lecture seule + générateur de snippet YAML pour la config
  avancée (issue_types, dev_start/end_status, rollback_transitions...),
  purge du cache.
- Accueil, panneau « Données Jira » : état des données (date, fraîcheur, liste de tickets, dernière action),
  bouton « Mettre à jour » qui annonce AVANT le clic s'il sera rapide (tickets modifiés) ou complet (et
  pourquoi) ; « Autres rechargements » : rechargement complet, changement de liste de tickets (projets ou
  JQL saisis dans l'application, prioritaires sur le .env), recalcul sans Jira, tableau « quel rechargement
  pour quel besoin ».
- Accueil : chargement des données (message de résumé après chaque chargement), ligne « Accès rapide »,
  signaux « À regarder » (chacun avec un lien vers la page ET l'onglet où creuser, ex. « Voir Flux › VSM »), « L'essentiel des 30 derniers jours » (chiffres clés et leur évolution, selon les
  filtres ; bloc replié ou ouvert mémorisé).
- Comité mensuel : parcours guidé (mois et périmètre, chiffres vs mois précédent, cas à expliquer,
  commentaires enregistrés, chiffres figés, PDF), chaîne de valeur par projet × type et son historique
  sur 12 mois (efficacité de flux, temps de la chaîne) ; export PDF et PowerPoint.
- Accueil, « À regarder » : signaux automatiques (attente qui double, étape au-delà de son seuil,
  anomalies urgentes sans mouvement, stock qui grossit, tickets ouverts au-delà du P85).
- Administration > Données, « Qualité des historiques » : tickets fermés sans travail, réouverts, statuts
  enchaînés en rafale, priorité changée après le début, dates incohérentes ; part des séjours < 1 h.
- Allers-retours par ticket (retours dans un statut déjà visité) : colonnes de la page Tickets, répartition et
  parcours dans Flux > VSM, part des tickets concernés au comité.
- Flux > VSM : temps en heures ouvrées (8 h) au choix, tickets en cours par étape, seuils d'alerte
  (vsm_step_alert_days).
- Filtres : bandeau des filtres actifs sur chaque page, réinitialisation, filtres qui suivent d'une page
  à l'autre, filtres enregistrés.
- Anomalies : délai de correction aligné sur l'Excel de suivi (DCAR 2), regroupement par livraison ou
  par résolution Jira, couverture de test par US (par quels tests, de quel projet, résultats
  d'exécution Xray).
- Administration > Assistant : réglages courants de workflow.yaml sans éditer le fichier (seules les
  lignes concernées sont modifiées, ancienne version sauvegardée).

## Structure du projet

```
jira-dashboard/
├── app.py                     # Point d'entrée Streamlit
├── .streamlit/
│   └── config.toml            # Thème visuel (couleurs, police)
├── .gitignore                 # Exclut .env, .venv, cache/, données locales
├── vues/
│   ├── 00_Accueil.py          # Chargement des données, synthèse transversale + export PDF
│   ├── 01_Dashboard.py        # Résumé exécutif (KPIs avec tendances, graphiques)
│   ├── 02_Sprint.py           # Committed/completed, burndown, velocity, capacité suggérée
│   ├── 03_Flux.py             # Analyse de flux, en 12 onglets (VSM, CFD, WIP, aging, débit, SPC...) ; détail : ui/
│   ├── 04_Previsions.py       # Prévisions Monte Carlo
│   ├── 05_DORA.py             # Indicateurs DORA
│   ├── 06_Tests_Xray.py       # Anomalies liées, densité défauts, Xray, en 4 onglets (détail : ui/)
│   ├── 07_Tickets.py          # Tableau détaillé, tendance des ré-estimations, exports
│   ├── 08_Programme.py        # Vue Programme (agrégation multi-projets)
│   ├── 09_Maturite.py         # Auto-évaluation de maturité (radar chart)
│   ├── 10_Administration.py   # Connexion, statuts, config, cache
│   ├── 11_Epics.py            # Vue par epic (Product Owner / Product Manager)
│   ├── 12_Versions.py         # Versions (releases) : avancement, dates, burnup
│   ├── 13_Dependances.py      # Dépendances & risques (tickets bloquants)
│   ├── 14_Roadmap.py          # Roadmap : Epics sur une frise (version souhaitée)
│   ├── 15_Requetes_Personnalisees.py  # Comptage/évolution via JQL configurable
│   └── 16_Guide_Indicateurs.py  # Définition, calcul, limites et lecture de chaque indicateur
├── services/
│   ├── jira_client.py         # Client API Jira (auth, pagination, Server/Data Center)
│   ├── jira_config.py         # Configuration .env, erreurs, nom de l'application
│   ├── jira_cloud.py          # Chemin Jira Cloud (search/jql, changelog bulkfetch)
│   ├── jira_discovery.py      # Statuts/types détectés, recherche d'identifiants de champs
│   ├── incremental.py         # Chargement incrémental (tickets modifiés seulement)
│   ├── sprint_membership.py   # Appartenance aux sprints depuis l'historique du champ Sprint
│   ├── business_days.py       # Durées en jours calendaires ou ouvrés
│   ├── field_inspector.py     # Inspection des champs d'un ticket (Administration)
│   ├── metrics.py             # Calcul des KPI par ticket, DataFrame central (réexporte les 3 modules suivants)
│   ├── workflow_config.py     # Lecture/validation de workflow.yaml, statuts par rôle et par type
│   ├── jira_fields.py         # Lecture des champs Jira (dates, Sprint, équipes, epic...)
│   ├── timeline.py            # Historique des transitions de statut, durées par statut
│   ├── dora.py                # Calcul des indicateurs DORA
│   ├── flow.py                # Calculs analyse de flux (CFD, SPC, classe de service...)
│   ├── time_per_status.py     # Temps par statut réel (goulots), réexporté par flow.py
│   ├── periods.py             # Étiquetage des périodes par leur début
│   ├── errors.py              # Journalisation des erreurs tolérées (logger jira_analytics)
│   ├── config_checks.py       # Contrôles de cohérence de workflow.yaml (barre latérale, Administration)
│   ├── verification.py        # Échantillon de tickets à vérifier dans Jira (Administration)
│   ├── completeness.py        # Complétude des champs utiles aux calculs (Administration)
│   ├── history_quality.py     # Qualité des historiques : fermés sans travail, réouverts, rafales... (Administration)
│   ├── home_signals.py        # Signaux « À regarder » de l'Accueil
│   ├── status_loops.py        # Allers-retours d'un ticket sur les statuts
│   ├── kpi_snapshots.py       # Chiffres figés du rapport mensuel (Accueil)
│   ├── usage.py               # Compteur local des pages consultées
│   ├── indicator_guide.py     # Contenu du guide des indicateurs
│   ├── forecast.py            # Prévisions Monte Carlo
│   ├── xray.py                # Anomalies liées, densité défauts, Xray
│   ├── sprint.py               # Rapports de sprint (velocity, burndown...)
│   ├── sprint_history.py      # Saisies manuelles par sprint (objectif, jours-dev, célérités de référence)
│   ├── priority_inflation.py  # Inflation des priorités (priorité à la création, rehaussements)
│   ├── programme.py           # Vue Programme (agrégation multi-projets)
│   ├── epics.py               # Agrégation par epic (Product Owner / Product Manager)
│   ├── versions.py            # Agrégation par version (avancement, burnup)
│   ├── roadmap.py             # Roadmap basée sur les Epics (frise, par Epic ou par version)
│   ├── config_sync.py         # Recalcule les tickets quand workflow.yaml change
│   ├── team_diagnostics.py    # Diagnostic des alias d'équipe (team_aliases)
│   ├── dependencies.py        # Risque de dépendance entre tickets
│   ├── estimation_stability.py # Ré-estimations pendant le développement
│   ├── export_report.py       # Génération du PDF de synthèse
│   ├── export_pptx.py         # Présentation PowerPoint du comité mensuel (graphiques natifs)
│   ├── maturity.py            # Auto-évaluation de maturité (radar chart)
│   ├── colors.py              # Palette de couleurs sémantiques partagée
│   ├── exports.py             # Exports Excel / CSV
│   ├── cache.py                # Cache st.cache_data + purge
│   └── filters.py             # Filtres partagés (sidebar)
├── ui/
│   ├── anomalies_detail.py    # Onglet « Détail anomalies » de la page Tests / Xray
│   ├── flux_predictability.py # Onglets Prévisibilité, Carte de contrôle, Classe de Service (Flux)
│   ├── flux_aging_wip.py      # Onglet Aging WIP (Flux)
│   └── flux_vsm.py            # Onglet VSM (Flux) ; calcul : services/vsm.py
├── config/
│   └── workflow.yaml          # Statuts métier, mapping, champ Sprint
├── cache/                     # Cache disque créé au premier lancement (purge-able, exclu de Git)
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### Option rapide : scripts de lancement

Deux scripts automatisent la création de l'environnement virtuel,
l'installation des dépendances, la création de `.env` (à partir de
`.env.example` si absent), et le lancement de l'application :

- **Linux / Mac** : `./run.sh` (rendez-le exécutable une première fois avec
  `chmod +x run.sh` si besoin)
- **Windows** : double-cliquez sur `run.bat`, ou lancez-le depuis un
  terminal

Au premier lancement, le script crée `.env` depuis `.env.example` et vous
invite à le compléter (`JIRA_URL`, `JIRA_PROJECT`, `JIRA_TOKEN`...) — les
lancements suivants réutilisent l'environnement déjà en place.

⚠️ **Sécurité** : `.env` contient votre vrai token Jira — ne le committez
jamais dans un dépôt Git (même privé). Le fichier `.gitignore` fourni
l'exclut déjà automatiquement si vous versionnez ce projet.

### Option manuelle

```bash
python3.13 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Mettre à jour l'application (nouvelle version)

Décompressez la nouvelle version (dans un nouveau dossier ou à la place de l'ancien) puis lancez
`run.bat` / `run.sh`. Votre configuration n'est pas perdue :

> Depuis la v194, les pages sont dans le dossier `vues/`. Si vous décompressez à la place de l'ancienne
> version, l'ancien dossier `pages/` est renommé automatiquement en `pages_avant_v194` au lancement
> (rien n'est supprimé) ; vous pouvez ensuite l'effacer.

- **`.env`** : sauvegardé à chaque lancement dans votre profil (`%USERPROFILE%\.jira-analytics\.env`
  sous Windows, `~/.jira-analytics/.env` sinon) dès qu'il est rempli ; s'il manque ou ne contient que
  les valeurs d'exemple, il est restauré automatiquement depuis cette sauvegarde.
- **Données enregistrées** (dernier chargement des tickets, sprints, maturité, chiffres figés, filtres
  enregistrés, commentaires du comité, compteur de pages) : hors du dossier de l'application, dans
  `%USERPROFILE%\.jira-analytics\data` (Windows) ou `~/.jira-analytics/data` — une mise à jour ne les
  efface pas. Les fichiers d'une version antérieure (dans `config/` et `cache/`) y sont repris
  automatiquement au premier lancement. Emplacement affiché dans Administration > Utilisation.
- `config/workflow.yaml` : celui du zip est à jour ; si vous l'avez modifié depuis, gardez le vôtre.

## Configuration

Les réglages courants (jours fériés, décompte, anomalies, mise en production, pages masquées) se font
sans éditer le fichier dans **Administration > 🧭 Assistant** : listes alimentées par vos statuts réels,
aperçu avant / après, seules les lignes concernées de `workflow.yaml` sont modifiées.

1. Copiez `.env.example` vers `.env`.
2. Renseignez vos identifiants Jira :

```
JIRA_APP_NAME=Mon Projet Analytics
JIRA_URL=https://votre-domaine.atlassian.net
JIRA_PROJECT=LIMU
JIRA_TOKEN=votre_token_api
JIRA_EMAIL=votre_email@example.com   # uniquement pour Jira Cloud
```

- **Jira Cloud** : renseignez `JIRA_EMAIL` + un *API token* (authentification
  Basic email/token).
- **Jira Server / Data Center** : laissez `JIRA_EMAIL` vide et utilisez un
  *Personal Access Token* dans `JIRA_TOKEN` (authentification Bearer).

⚠️ **Sécurité** : aucun token n'est écrit en dur dans le code. Ne committez
jamais votre fichier `.env` réel.

## Interface d'administration vs workflow.yaml : quoi éditer où ?

Volontairement, **tout n'est pas éditable depuis l'UI**. Répartition :

- **Dans l'UI (page Administration)** : le mapping des statuts, la détection
  des champs Sprint et Story Points — ces réglages bénéficient de données
  Jira live pour être validés (comparaison avec les statuts réellement
  détectés, auto-détection par schéma technique).
- **Dans `config/workflow.yaml`** : la table `statuts` (nature et rôles de chaque statut, phases par
  type), `issue_types`, `rollback_transitions`, `defect_link_labels`, `test_link_labels`,
  `sprint_field_by_project`... Ce sont des structures imbriquées, des
  décisions de configuration initiale (pas d'usage quotidien), qui
  bénéficient de rester dans un fichier versionnable (`git diff`, revue,
  rollback) plutôt que dans un formulaire qui écrit silencieusement sur
  disque.

Pour ces derniers, la page Administration propose un encart **"Configuration
avancée"** : lecture seule des valeurs actuelles + générateur de snippet
YAML à copier-coller (ne modifie jamais le fichier automatiquement).

## Référence de workflow.yaml

Le fichier ne garde qu'un commentaire court par clé ; le détail est ici. Une clé absente prend sa valeur par
défaut. Les contrôles de cohérence (barre latérale, Administration) signalent fautes de frappe et oublis.

### Table des statuts (`statuts`, depuis la v191)

Une ligne par statut, dans l'ordre du workflow : `Statut: {nature: ..., rôle: ..., ...}`. L'application en
déduit les anciennes listes ; une ancienne clé encore écrite dans le fichier l'emporte sur la table (le
contrôle de configuration le signale). Accents et majuscules des noms de champs indifférents.

| Champ | Valeurs | Remplace | Effet |
|---|---|---|---|
| `nature` | `amont` · `travail` · `attente` · `suspendu` · `fin` · `annulé` | `backlog_statuses`, `active_statuses`, `suspended_statuses`, `closing_statuses`, `cancelled_statuses` | amont et suspendu : exclus de l'Aging WIP ; travail / attente : efficacité de flux et VSM (tout statut non « travail » ni « amont » compte comme attente) ; fin : date de fermeture, Lead Time, délais d'anomalies « → terminée » ; annulé : retiré des livraisons et avancements |
| `rôle` | `analyse_metier`, `analyse_technique`, `go_pour_dev`, `en_cours_de_dev`, `livre`, `en_test`, `approuve`, `ferme`, `en_attente_info`, `en_recette` (optionnel : phase Recette / UAT), `open`, `prise_en_compte` (un ou une liste) | `status_mapping`, `status_aliases` | phases et dates par défaut de la page Tickets (Analyse, Développement, Tests, Recette...). `ferme` = fin du Lead Time ; `open` et `prise_en_compte` ne servent qu'au contrôle des statuts (Administration). Le premier statut d'un rôle est son statut « principal » (affiché dans Administration > Configuration) |
| `colonne` | nom de colonne | `board_columns` | regroupe des statuts en colonnes de board (Aging WIP, VSM) ; casse indifférente |
| `parcours: oui` | | `workflow_order` | étape du chemin principal ; ordre des étapes de la VSM à égalité de position |
| `spécial: oui` | | `special_statuses` | statut hors chemin (diagnostic des statuts) |
| `clôture_finale: oui` | | `final_closing_statuses` | fin du « Lead Time jusqu'à clôture » et de l'« Attente de clôture » (défaut : rôle `ferme`) |
| `déploiement: oui` | | `deployment_statuses` | mise en production (DORA, Accueil, comité) pour les projets à source `statut` |
| `début_dev`, `fin_dev`, `début_revue`, `début_test`, `fin_test` | types : `Story`, ou `PROJET:Type` (prioritaire) | `dev_start_status`, `dev_end_status`, `review_start_status`, `test_start_status`, `test_end_status` | phases Développement (début dev → fin dev), Revue Tech (début revue → début tests), Tests (début → fin des tests). Le premier statut rencontré dans l'historique compte. Sans valeur pour un type : rôles par défaut (fin de dev = `en_test`, tests = `en_test` → `approuve`, pas de Revue Tech) |
| `anomalie_prête`, `anomalie_livraison` | projets | `anomaly_ready_status`, `anomaly_delivery_status` | départ du délai de correction (« prête ») et fin des mesures « → livraison » (DERNIER passage) |
| `anomalie_réentrée_exclue` | projets | `anomaly_reentry_excluded_statuses` | en cas de réentrée dans « prête » ou « livraison », séjours dans ces statuts non comptés (DCAR) |

Depuis l'application (Assistant, Administration), une modification de ces listes met à jour la table.
**Administration > Assistant > Classer les statuts** : tableau de vos statuts (ceux rencontrés dans les tickets
mais absents de la table en tête), où l'on choisit la nature, la colonne de board et le chemin principal ;
rôles et phases restent dans le fichier.

### Autres clés

| Clé | Rôle |
|---|---|
| `timezone` | fuseau des dates (Jira renvoie de l'UTC) ; un ticket fermé à 0 h 30 heure de Paris le 1er compte pour ce mois. Sous Windows, paquet `tzdata` (requirements.txt) |
| `delay_days`, `anomaly_delay_days` | décompte `calendaires` ou `ouvrés` (week-ends et `non_working_days` exclus), général / délais d'anomalies. Choisir le même que vos références (Excel, objectifs) |
| `non_working_days` | jours fériés AAAA-MM-JJ ; rappel à partir de novembre pour l'année suivante (Assistant : ajout en un clic) |
| `csv_format` | export CSV proposé par défaut : `fr` (; et virgule décimale) ou `international` |
| `status_renames_by_project` | renomme un statut pour un projet (statut courant ET historique), quand un même libellé a deux sens |
| `rollback_transitions` | retours arrière comptés (page Flux) |
| `cancelled_resolutions` | résolutions d'une anomalie annulée : comptée dans les créées, exclue des corrigées |
| `deployment_source_by_project` | `statut` (défaut) ou `version` : mise en production = date de sortie de la Fix Version publiée |
| `issue_types`, `excluded_issue_types` | groupes de types (anomaly, feature, task, test...) ; types exclus par défaut de toutes les analyses (case dans la barre latérale) |
| `sprint_field`, `story_points_field`, `epic_field` | identifiants des champs. **Détectés automatiquement** (v191) au chargement s'ils sont absents : Sprint et Epic Link par leur type technique, Story Points par son nom exact ; rien n'est deviné en cas d'ambiguïté. Résultat dans `detected_fields.json` (dossier des données) ; la clé écrite l'emporte |
| `sprint_field_by_project`, `story_points_field_by_project`, `environment_field_by_project` | même champ, identifiant différent selon le projet |
| `environment_changelog_field_names` | nom du champ environnement dans l'historique Jira (défaut : Environnement, Environnement concerné, Environment) : signale les anomalies dont l'environnement a changé (v200) |
| `story_points_changelog_field_names` | nom du champ Story Points dans l'historique, si l'identifiant n'y figure pas (ré-estimations, page Sprint) |
| `team_field` | « Équipe » : projet Jira par défaut ; `Composant`, `Assigné` ou un customfield |
| `severity_field`, `environment_field`, `detected_version_field` | sévérité (jamais remplacée par la priorité), environnement de l'anomalie, version détectée (défaut : Affects Version/s) |
| `epic_target_version_field`, `epic_issue_types`, `roadmap_version_dates` | Roadmap : version souhaitée des Epics, types considérés comme Epic, dates de versions absentes de Jira |
| `anomaly_working_hours` | journée de 8 h des délais d'anomalies (sans pause) |
| `anomaly_urgent_priorities` | départ du « délai depuis la priorité » = max(prête, dernière ENTRÉE dans une de ces priorités) |
| `anomaly_default_measure`, `anomaly_group_by` | mesure affichée par défaut ; mois de rattachement (`mesure` ou `résolution`) |
| `anomaly_delay_fallback_to_dev_start` | anomalie jamais « prête » : départ au début du dev (`true`) ou exclue (`false`) |
| `anomaly_fix_targets_days` | objectifs par priorité, en journées ouvrées de 8 h |
| `defect_link_labels`, `test_link_labels`, `blocking_link_labels` | libellés de liens (anomalie → ticket, test → ticket, ticket bloqué → bloqueur), lus des deux côtés quand c'est utile ; voir l'encart de diagnostic de la page concernée |
| `incident_environments` | limite le « ≈ MTTR » aux anomalies de ces environnements |
| `test_passed_statuses`, `test_failed_statuses` | taux de réussite des Test Executions (statut du ticket, pas de chaque test) |
| `team_aliases` | nom actuel d'une équipe : ses anciens noms |
| `custom_ticket_queries` | JQL complet, ou un critère par projet ; JQL entre guillemets ; n'hérite pas des filtres |
| `hidden_pages`, `home_cards`, `vsm_step_alert_days` | pages masquées ; cartes de l'Accueil et leur ordre ; seuils d'alerte par étape de la VSM |
| `home_signals` | seuils des signaux « À regarder » de l'Accueil (défauts) : `attente_facteur` (2) et `attente_hausse_min_jours` (0,5) pour une attente en hausse ; `anomalie_inactive_jours` (10) ; `stock_ecart_min` (5) et `stock_ecart_pct` (20) pour un stock qui grossit ; `anciennete_percentile` (85) ; alertes de fiabilité : `sejours_courts_pct` (30), `priorites_hausse_points` (10), `retours_hausse_points` (10) ; `nb_max` (6) ; `desactives` : liste parmi attente, seuil, anomalies, stock, anciennete, sejours_courts, priorites, retours |

## Multi-projets / multi-équipes

L'application n'est pas figée sur un seul projet :

- **`JIRA_APP_NAME`** : nom affiché dans les titres de pages et l'en-tête,
  pour réutiliser l'application sur un autre projet/équipe sans toucher au
  code (ex: "Analytics Équipe Paiement").
- **`JIRA_PROJECT`** accepte plusieurs projets séparés par des virgules
  (ex: `PROJ1,PROJ2,PROJ3`) pour un usage multi-projets.
- **`JIRA_JQL`** (optionnel) remplace entièrement la construction
  automatique à partir de `JIRA_PROJECT` : utile pour un board
  multi-projets, un filtre Jira existant, ou toute restriction spécifique
  (composant, label, sprint actif...). Voir `.env.example` pour des
  exemples.
- **Liste de tickets choisie dans l'application** (Accueil > Autres rechargements > Changer la liste de
  tickets) : projets ou requête JQL, enregistrés dans `ticket_scope.json` (dossier des données) et
  prioritaires sur `JIRA_PROJECT` / `JIRA_JQL` ; « Revenir à la liste du .env » les supprime.
- **`config/workflow.yaml`** : tous les statuts, workflows par type de
  ticket, alias, et libellés de liens Xray sont pilotés par ce fichier —
  aucun nom de statut n'est en dur dans le code. Chaque nouveau projet
  nécessite de vérifier/adapter ce fichier (page **Administration** pour
  le diagnostic des statuts détectés et du mapping).
- **Export CSV** : sélecteur de format (France `;`/`,` ou International
  `,`/`.`) directement dans la page Tickets au moment de l'export, avec un
  défaut configurable via `csv_format` dans `workflow.yaml`.
- **Vue Programme** (page dédiée) : comparatif des indicateurs clés entre
  équipes, tendance de débit par équipe.

### Équipes distinguées sans plusieurs projets Jira

Si vous n'avez qu'**un seul projet Jira** mais que vos équipes se
distinguent autrement (ex: par Composant), la colonne "Équipe" (utilisée
par la Vue Programme et le filtre correspondant) vaut le Projet Jira par
défaut, mais peut être surchargée :

```yaml
team_field: Composant
```

Accepte aussi `Assigné`, ou un champ personnalisé brut
(`customfield_XXXXX`). Repli automatique sur le Projet si la valeur est
vide pour un ticket donné.

De même, si votre instance utilise un champ **Sévérité** distinct de la
Priorité standard Jira (fréquent sur les workflows QA/Xray) :

```yaml
severity_field: customfield_10030
```

Aucun repli sur la Priorité : sévérité et priorité sont deux notions distinctes,
jamais mélangées (graphiques séparés sur la page Tests / Xray).

### Vue Epics (Product Owner / Product Manager)

La page **Epics** regroupe les tickets par epic parente pour un pilotage au
niveau thème/fonctionnalité. Détection automatique sans configuration pour
les projets Jira **"gérés par l'équipe"** (nouvelle génération, via le champ
natif `parent`). Pour les projets **classiques**, renseignez l'identifiant
du champ personnalisé "Epic Link" de votre instance :

```yaml
epic_field: customfield_10014
```

### Projets avec des workflows ou des champs différents

Si vos projets utilisent le **même nom de type** de ticket (ex: "Story")
mais avec des **workflows différents**, `dev_start_status`,
`dev_end_status`, `test_start_status` et `test_end_status` acceptent une
clé composite `"Projet:Type"`, prioritaire sur la simple clé `"Type"` :

```yaml
dev_end_status:
  "PROJA:Story": [En test]
  "PROJB:Story": [Code Review]
```

Si vos projets utilisent des **champs personnalisés différents** pour le
Sprint ou les Story Points (schémas créés indépendamment), surchargez-les
par projet :

```yaml
sprint_field_by_project:
  PROJA: customfield_10020
story_points_field_by_project:
  PROJA: customfield_10016
```

Les projets non listés continuent d'utiliser la valeur globale
(`sprint_field` / `story_points_field`).

## Sécurité

- **Accès limité à votre ordinateur** : `.streamlit/config.toml` contient
  `server.address = "localhost"`. Sans ce réglage, n'importe qui sur le même réseau
  (bureau, VPN, Wi-Fi) pourrait ouvrir l'application, sans mot de passe, voir les données
  Jira récupérées avec votre token et modifier la configuration. Pour la partager
  volontairement, remplacez par `"0.0.0.0"` et placez-la derrière une authentification.
  Lancez l'application depuis son dossier (`run.sh` / `run.bat` le font) pour que ce
  fichier soit lu.
- **Token Jira** : uniquement dans `.env` (jamais versionné). Préférez un compte de service
  en lecture seule, avec un token qui expire ; révoquez tout token qui a été affiché ou
  partagé.
- **Données sur le disque, en clair** : dernier chargement (dossier de cache), historiques,
  chiffres figés, exports. Sans risque sur votre poste ; attention si `APP_DATA_DIR`
  pointe vers un partage réseau.
- **Dépendances figées** (`requirements.txt`, versions testées). Avant de mettre à jour :
  `pip install -r requirements-dev.txt`, puis `pytest` et `pip-audit -r requirements.txt`
  (failles connues).
- `JIRA_VERIFY_SSL=false` désactive la vérification des certificats : à éviter.

## Dépannage réseau (timeouts, SSL)

Si vous obtenez une erreur du type `Read timed out` lors du chargement des
tickets (fréquent sur les réseaux d'entreprise / VPN / instances Jira sous
forte charge) :

1. Augmentez `JIRA_TIMEOUT` dans votre `.env` (ex : `120`).
2. Réduisez le nombre de tickets demandés (champ "Nombre max de tickets" sur
   la page d'accueil) pour un premier test.
3. L'application ne demande déjà que les champs strictement nécessaires
   (et non `fields=*all`), pagine par lots de 50 tickets (voir `JIRA_PAGE_SIZE`)
   et récupère les pages en parallèle par lots de 4 (voir `JIRA_MAX_WORKERS`),
   avec 3 tentatives automatiques par page en cas de timeout ponctuel.
4. Si vous obtenez une erreur SSL (certificat auto-signé), vous pouvez
   positionner `JIRA_VERIFY_SSL=false` dans `.env` (à utiliser avec prudence,
   idéalement uniquement en interne/test).

## Performance sur de gros volumes (ex : 2000 tickets)

Pour accélérer significativement le chargement de gros projets :

- **`JIRA_MAX_WORKERS`** (défaut `4`) : les pages de tickets sont récupérées
  en parallèle plutôt que page par page. Avec 4 workers, le temps total est
  environ divisé par 4 par rapport à un chargement strictement séquentiel.
  Augmentez prudemment (ex: 6-8) si votre instance Jira le supporte bien ;
  remettez à `1` si vous soupçonnez une surcharge du serveur.
- **`JIRA_PAGE_SIZE`** (défaut `50`) : nombre de tickets par requête. Une
  valeur plus grande réduit le nombre total de requêtes HTTP (moins
  d'overhead réseau), mais augmente la taille de chaque réponse — à ajuster
  selon la latence/capacité de votre instance.
- Une **barre de progression** s'affiche sur la page d'accueil pendant le
  chargement, avec le nombre de tickets récupérés en temps réel.
- Le cache (`st.cache_data`, TTL 15 min) évite de re-télécharger les mêmes
  données à chaque navigation entre pages.

## Export CSV et compatibilité Excel (France)

L'export CSV utilise volontairement `;` comme séparateur et `,` comme
séparateur décimal (plutôt que les standards anglo-saxons `,` et `.`), avec
une ligne d'en-tête `sep=;` reconnue nativement par Excel : c'est le format
attendu par Excel en paramètres régionaux français, qui sinon affiche tout
le contenu dans une seule colonne mal découpée. Le fichier est encodé en
UTF-8 avec BOM pour un affichage correct des caractères accentués.

## Lancement

```bash
streamlit run app.py
```

(ou `./run.sh` / `run.bat`, voir la section Installation, qui automatisent
également la création de l'environnement et des dépendances)

Puis, sur la page d'accueil, cliquez sur **Mettre à jour les données**
pour interroger Jira et alimenter les autres pages.

Chargement incrémental : le dernier chargement est gardé dans le dossier de cache.
À l'ouverture de l'application, il est réaffiché immédiatement (sans appel à Jira) ;
**Mettre à jour les données** ne récupère ensuite que les tickets modifiés depuis, et
retire ceux qui ont été supprimés ou sont sortis du périmètre. Un rechargement complet
est fait automatiquement après 7 jours, ou si la connexion, la requête, les champs
demandés ou le nombre maximum de tickets changent ; le bouton **Rechargement complet**
le force à tout moment, et la purge du cache (Administration) l'efface.

## Personnalisation du workflow

Le mapping des statuts métier (utilisé dans tous les calculs de KPI) est
défini dans `config/workflow.yaml`. Il peut être modifié :

- directement dans le fichier YAML ;
- ou depuis la page **Administration** de l'application (formulaire de
  configuration des statuts métier), qui réécrit le fichier YAML.

Le champ personnalisé Jira utilisé pour le Sprint (`customfield_10020` par
défaut) est également configurable depuis cette page si votre instance
utilise un autre identifiant de champ.

## Cache

Les appels à l'API Jira sont mis en cache via `st.cache_data` (TTL de 15
minutes) afin de limiter la charge sur l'instance Jira. Le cache peut être
purgé manuellement depuis la page **Administration**.

## Notes de calcul des KPI

| KPI | Définition |
|---|---|
| Lead Time | Date de fermeture − Date de création |
| Cycle Time | 1ère entrée en développement → 1ère entrée en statut de fermeture |
| Temps Analyse | Analyse Métier → Go pour Dev |
| Temps Analyse Technique | Temps cumulé passé dans Analyse Technique |
| Temps Développement | 1ère entrée en développement → 1ère entrée dans le(s) statut(s) de fin de dev configuré(s) (par défaut : En test). Repli sur la date de fermeture si ce statut n'est jamais atteint. Configurable par type de ticket via `dev_end_status` dans `config/workflow.yaml`. |
| Temps Tests | 1ère entrée dans le(s) statut(s) de début de tests → 1ère entrée dans le(s) statut(s) de fin de tests configurés (par défaut : En test → Approuvé). Vide si le type de ticket n'a pas d'étape équivalente (pas de repli automatique, contrairement à Développement). Configurable par type de ticket via `test_start_status` / `test_end_status` dans `config/workflow.yaml`. |
| Temps Attente Info | Temps cumulé passé dans le statut d'attente info |

Les noms de statuts réels dépendent entièrement de `config/workflow.yaml`
(`status_mapping`, `status_aliases`) : les libellés ci-dessus sont les rôles
métier, pas des chaînes en dur.

## Heure locale, jours ouvrés, sprints

- `timezone` (ex. `Europe/Paris`) : les dates Jira (UTC) sont converties à l'heure locale ;
  les regroupements par jour / semaine / mois et les âges suivent l'heure locale.
- `delay_days: calendaires | ouvrés` et `non_working_days` (jours fériés) : décompte de
  toutes les durées issues de l'historique. Choisissez le même que vos références.
- Sprints : l'appartenance d'un ticket à un sprint est reconstruite depuis l'historique du
  champ Sprint (engagé au démarrage, ajouté, retiré), comme le rapport de sprint de Jira.

## Notes de calcul DORA

Approximations calculées depuis Jira (détail dans le Guide des indicateurs) :

| Indicateur | Calcul |
|---|---|
| Fréquence de livraison (≈ Deployment Frequency) | Jours de mise en production : statut de `deployment_statuses`, ou, pour les projets de `deployment_source_by_project` à `version` (ex. LIMU), date de sortie des Fix Versions publiées |
| Cycle Time (≈ Lead Time for Change) | Début du développement → fermeture |
| Résolution des anomalies (≈ MTTR) | Création → fermeture des anomalies (option `incident_environments`) |
| Retours en développement (≈ Change Failure Rate) | % de tickets ayant connu une transition de `rollback_transitions` |

## Tests automatiques

Une batterie de tests sur tickets synthétiques (phases, périodes, aperçu avant/après, travail vs
attente, alertes WIP...) se lance avec :

    pip install -r requirements-dev.txt
    python -m pytest

Les tests utilisent leur propre configuration : ils ne dépendent pas de votre `config/workflow.yaml`.

## Garder vos données hors du dossier de l'application

C'est le comportement par défaut depuis la v158 : `%USERPROFILE%\.jira-analytics\data` (Windows) ou
`~/.jira-analytics/data`. Pour un autre dossier (ex. un lecteur sauvegardé), définissez `APP_DATA_DIR`
(dans `.env` ou dans l'environnement). Vous pouvez remplacer le dossier de l'application à chaque mise à
jour sans rien perdre. `config/workflow.yaml` reste dans le dossier de l'application.

## Anomalies : contrôle des données, objectifs, âge du backlog (v117)

- **Contrôle des données** (page Tests Xray, encart « 🩺 ») : % d'anomalies avec environnement / sévérité / version
  détectée / statut « prête », terminées exclues du délai, statuts non classés dans le workflow.
- **`anomaly_delay_fallback_to_dev_start: true`** : les anomalies sans passage par « prête » partent du début du dev.
- **`anomaly_fix_targets_days`** : objectifs de délai par priorité (jours) ; % corrigées dans les temps et anomalies
  ouvertes en dépassement.
- **Âge du backlog par priorité** : tranches < 7 j, 7-30 j, 30-90 j, > 90 j.
- **Page Versions** : date estimée = célérité par jour-développeur × effectif prévu (repli : débit par jour ouvré).
- **Page Sprint** : saisie groupée des jours-développeur et effectifs de tous les sprints.
- **Comité mensuel** (remplace le rapport mensuel de l'Accueil depuis la v173) : chiffres du mois, cas à
  expliquer, commentaires, chiffres figés et PDF.

## Anomalies : réglages des délais (v142 à v172)

| Clé de workflow.yaml | Rôle |
|---|---|
| `anomaly_delay_days` | Décompte des délais d'anomalies (`ouvrés` = comme DCAR 2), indépendant de `delay_days` |
| `anomaly_default_measure` | Mesure affichée par défaut (`Depuis la priorité → livraison` = DCAR 2) |
| `anomaly_group_by` | Mois de rattachement : `mesure` (livraison / fermeture) ou `résolution` (Resolved Jira, comme une vue Structure) |
| `anomaly_urgent_priorities` | Priorités urgentes ; seule l'ENTRÉE dans l'urgence relance le délai (High → Highest non) |
| `anomaly_delivery_status` | Statut de livraison par projet ; le DERNIER passage compte |
| `test_link_labels` | Lien de test ; lu des deux côtés (« tests » / « is tested by ») |
| `deployment_source_by_project` | Mise en production d'après le statut (défaut) ou la version Jira publiée |
| `hidden_pages` | Pages masquées du menu |

La plupart se règlent aussi dans **Administration > 🧭 Assistant**.

## Intégration continue

`.github/workflows/jira-dashboard-tests.yml` (à la racine du dépôt) lance, à chaque push ou pull request
qui touche l'application : pyflakes (variables et imports inutiles), les tests (`pytest`), puis le contrôle
des failles connues des dépendances (`pip-audit`, informatif). Aucun accès à Jira ni secret n'est utilisé.
