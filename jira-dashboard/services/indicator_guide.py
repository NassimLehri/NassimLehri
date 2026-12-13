"""
services/indicator_guide.py
===========================
Fiche des indicateurs (page « Guide des indicateurs » et export Markdown pour
le comité) : définition, calcul exact (avec les clés de workflow.yaml qui le
pilotent), limites et bonne lecture. Le contenu suit le code de
services/metrics.py, flow.py, anomalies.py, sprint.py, dora.py et xray.py :
le mettre à jour en même temps qu'un calcul change.
"""

from __future__ import annotations

from typing import Dict, List

from services.dora import INDICATORS

Indicator = Dict[str, str]

GUIDE: List[Dict[str, object]] = [
    {
        "section": "Délais par ticket",
        "intro": "Calculés pour chaque ticket à partir de l'historique des statuts (changelog Jira). "
                 "En jours calendaires, week-ends compris, ou en jours ouvrés selon delay_days "
                 "(jours fériés : non_working_days). Un début ou une fin introuvable "
                 "laisse la valeur vide : le ticket est alors exclu de la moyenne, sans erreur.",
        "items": [
            {"nom": "Lead Time (j)",
             "definition": "Durée totale de traitement d'un ticket, de sa création à sa fermeture.",
             "calcul": "Création → passage dans un statut du rôle « ferme » (status_mapping / "
                       "status_aliases.ferme ; sur LIMU, Approuvé). Ticket rouvert : la DERNIÈRE fermeture "
                       "(après la dernière réouverture) ; rouvert et toujours ouvert : pas de fermeture, il est "
                       "en cours. Repli : date de résolution Jira.",
             "limites": "Inclut l'attente en backlog : un ticket créé longtemps avant d'être priorisé a un "
                        "Lead Time élevé sans que l'équipe ait été lente.",
             "lecture": "Délai vu par le demandeur. Suivre la médiane et le P85 plutôt que la moyenne."},
            {"nom": "Lead Time jusqu'à clôture (j) et Attente de clôture (j)",
             "definition": "Même chose jusqu'à la clôture FINALE (Fermé / Done), et le temps entre "
                           "fermeture « métier » et clôture finale.",
             "calcul": "Création → premier statut de final_closing_statuses (repli : résolution Jira).",
             "limites": "N'a de sens que si la clôture finale est un vrai jalon et pas un nettoyage "
                        "groupé de tickets.",
             "lecture": "Une attente de clôture élevée signale un traitement administratif tardif, "
                        "pas un problème de développement."},
            {"nom": "Cycle Time (j)",
             "definition": "Durée de réalisation : du début du développement à la fermeture.",
             "calcul": "Premier statut de dev_start_status (par type, ou PROJET:Type ; pour un ticket "
                       "avec sous-tâches, le plus tôt des débuts de ses sous-tâches) → DERNIÈRE fermeture "
                       "(ticket rouvert : le retravail est compté).",
             "limites": "Dépend directement de dev_start_status : un statut de début de dev oublié "
                        "laisse la valeur vide (voir les contrôles de cohérence, Administration).",
             "lecture": "Indicateur central de prévisibilité (page Flux) : engagement du type « 85 % "
                        "des tickets terminés en X jours ou moins »."},
            {"nom": "Temps de réaction (j)",
             "definition": "Temps avant que le travail commence.",
             "calcul": "Création → début du développement.",
             "limites": "Mesure surtout la priorisation et la taille du backlog.",
             "lecture": "À comparer au Cycle Time : si la réaction domine, le levier est la "
                        "priorisation, pas la vitesse de réalisation."},
            {"nom": "Analyse (j) et Analyse technique (j)",
             "definition": "Temps passé en analyse fonctionnelle puis technique.",
             "calcul": "Analyse : premier statut analyse_metier → premier « Go pour dev ». Analyse "
                       "technique : temps CUMULÉ dans les statuts analyse_technique.",
             "limites": "Vide si le ticket ne passe pas par ces statuts (fréquent pour les anomalies).",
             "lecture": "Utile pour repérer les sujets mal préparés (analyse longue, ou nulle puis "
                        "retours en développement)."},
            {"nom": "Développement (j)",
             "definition": "Temps de réalisation avant la revue ou les tests.",
             "calcul": "Début du développement → premier statut de dev_end_status (par type ; par défaut "
                       "le rôle en_test). Repli : fermeture.",
             "limites": "Ne distingue pas le travail réel de l'attente à l'intérieur de la phase "
                        "(voir « Travail vs attente »).",
             "lecture": "À lire avec la Revue Tech et les Tests pour situer le goulot."},
            {"nom": "Revue Tech (j)",
             "definition": "Temps en revue technique.",
             "calcul": "Premier statut de review_start_status → début des tests (repli : fermeture). "
                       "Vide si review_start_status n'est pas configuré pour le type.",
             "limites": "Sur LIMU, « Livré » ouvre la revue : l'attente avant revue y est comptée.",
             "lecture": "Une revue longue est souvent de l'attente de disponibilité d'un relecteur."},
            {"nom": "Tests (j)",
             "definition": "Temps de test.",
             "calcul": "Premier statut de test_start_status → premier statut de test_end_status "
                       "(par type ; par défaut En test → Approuvé). Pour les anomalies LIMU, "
                       "le départ est Livré (pas de phase de revue).",
             "limites": "Vide pour Task / Sub-task (pas de phase de tests distincte).",
             "lecture": "Des tests longs avec beaucoup de retours en développement signalent un "
                        "problème de qualité en amont."},
            {"nom": "Attente info (j)",
             "definition": "Temps cumulé où le ticket attend une information.",
             "calcul": "Somme du temps passé dans le rôle en_attente_info (« En attente info »).",
             "limites": "Ne voit que ce statut : une attente non signalée dans Jira n'apparaît pas.",
             "lecture": "Dépendance vers le métier ou d'autres équipes."},
        ],
    },
    {
        "section": "Flux (page Flux)",
        "intro": "Analyse Kanban/Lean du système de travail, au-delà des tickets pris un par un.",
        "items": [
            {"nom": "VSM (Value Stream Map)",
             "definition": "Chaîne de valeur du workflow : chaque étape, dans l'ordre du parcours, avec le temps "
                           "qu'on y passe et sa nature (travail, attente, amont).",
             "calcul": "Retours arrière (arcs rouges) : passage vers une étape plus tôt dans le parcours, en % des "
                       "tickets. Comparaison : deux périodes (N derniers mois vs N précédents, tickets terminés), ou "
                       "une carte par projet, par type de ticket ou par couple projet × type (6 au plus). Export PNG : "
                       "icône 📷 de la barre d'outils du graphique. Pour chaque ticket (terminés seulement par défaut), temps cumulé dans chaque statut (ou "
                       "colonne de board, board_columns), statuts de fin (closing_statuses) exclus. Par étape : "
                       "nombre et % de tickets, moyenne, médiane, P85, P95. Nature : travail (active_statuses), "
                       "amont (backlog_statuses), attente (le reste). Ordre : position médiane de la première "
                       "entrée dans l'étape, puis workflow_order. Temps de la chaîne = somme de la statistique "
                       "choisie sur les étapes affichées ; efficacité = travail / (travail + attente). Temps : selon "
                       "delay_days, ou en heures ouvrées (journées de 8 h, anomaly_working_hours, comme les délais "
                       "d'anomalies). « En cours » = tickets non terminés actuellement dans l'étape. Seuils d'alerte "
                       "(vsm_step_alert_days) : étape signalée (bordure orangée, ⚠) si sa statistique dépasse le "
                       "seuil ; repris au comité et dans les signaux de l'Accueil.",
             "limites": "La somme des médianes n'est pas la médiane du temps total (affichée sous la carte). "
                        "Plusieurs projets ou types mélangent des workflows différents : filtrer.",
             "lecture": "Les longues étapes d'attente sont les premières à réduire ; comparer médiane et P85 / P95 "
                        "pour repérer les étapes imprévisibles."},
            {"nom": "Aging WIP",
             "definition": "Âge des tickets en cours dans leur statut (ou colonne de board) actuel.",
             "calcul": "Tickets non fermés, hors backlog_statuses et suspended_statuses (cases pour les "
                       "réinclure) ; par colonne si board_columns est renseigné.",
             "limites": "Un ticket oublié dans un statut actif fausse la lecture : le traiter dans Jira.",
             "lecture": "Le meilleur signal AVANT qu'un délai explose : comparer chaque âge au P85 du "
                        "Cycle Time historique."},
            {"nom": "Débit",
             "definition": "Nombre de tickets terminés par période.",
             "calcul": "Tickets dont le statut est dans closing_statuses, comptés à leur date de "
                       "fermeture.",
             "limites": "Compte des tickets, pas leur taille.",
             "lecture": "Base des prévisions Monte Carlo ; chercher la stabilité plus qu'un niveau."},
            {"nom": "Efficacité de flux",
             "definition": "Part du Lead Time passée dans des phases de travail.",
             "calcul": "Flow Time / Lead Time, où Flow Time = Analyse + Analyse technique + "
                       "Développement + Revue Tech + Tests.",
             "limites": "Les phases comptent comme « travail » même quand le ticket attend à "
                        "l'intérieur : surestime l'efficacité réelle.",
             "lecture": "Préférer « Travail vs attente » pour l'efficacité réelle."},
            {"nom": "Travail vs attente",
             "definition": "Répartition du Cycle Time entre travail réel et attente.",
             "calcul": "Temps dans active_statuses = travail ; tout autre statut non backlog = attente. "
                       "Classe les statuts d'attente par temps perdu.",
             "limites": "Dépend entièrement de active_statuses (liste encore à valider).",
             "lecture": "Le classement des files d'attente indique où agir en premier."},
            {"nom": "Carte de contrôle, classes de service, distribution du flux",
             "definition": "Variabilité du Cycle Time (limites à 2 et 3 écarts-types), Cycle Time par "
                           "priorité, répartition des types de travail terminés.",
             "calcul": "À partir du Cycle Time des tickets terminés.",
             "limites": "Peu de tickets = limites peu fiables.",
             "lecture": "Un point hors limites est un signal à investiguer, pas un verdict."},
            {"nom": "Allers-retours (par ticket)",
             "definition": "Nombre de retours d'un ticket dans un statut déjà visité, et statuts concernés.",
             "calcul": "Parcours des statuts (statut de création compris, doublons consécutifs fusionnés) ; "
                       "chaque nouveau passage dans un statut déjà visité compte 1 (En cours de dev -> En test -> "
                       "En cours de dev : 1). Statuts de fin (closing_statuses) exclus : une réouverture compte une "
                       "fois. Colonnes « Changements de statut », « Allers-retours », « Statuts revisités » (page "
                       "Tickets) ; répartition, tickets les plus concernés et parcours dans Flux > VSM ; part des "
                       "tickets avec aller-retour et moyenne par ticket au comité.",
             "limites": "Aucun ordre de workflow supposé (à la différence des retours arrière de la VSM) : un "
                        "aller-retour vers « En attente info » compte aussi.",
             "lecture": "Beaucoup d'allers-retours entre développement et test : qualité ou définition du "
                        "« prêt » à revoir ; vérifier le parcours avant de conclure."},
            {"nom": "Engagement de délai par type (Prévisibilité)",
             "definition": "Pour chaque type de ticket : P50, P85, P95 du Cycle Time, dispersion P85 / P50 et part "
                           "des tickets terminés en au plus 5, 10, 20, 40 jours.",
             "calcul": "Tickets terminés de la sélection ayant un Cycle Time.",
             "limites": "Peu fiable sous 10 tickets.",
             "lecture": "Dispersion proche de 1 : délais réguliers ; au-delà de 2 : le pire cas raisonnable est "
                        "loin du cas typique. Le P85 est le repère pour s'engager sur un délai."},
        ],
    },
    {
        "section": "Anomalies (page Tests / Xray)",
        "intro": "Mesures propres aux tickets du groupe « anomaly » (issue_types.anomaly).",
        "items": [
            {"nom": "Délai de correction (j)",
             "definition": "Temps de correction d'une anomalie prête à être traitée.",
             "calcul": "Premier statut de anomaly_ready_status du projet (LIMU : Go pour Dev ; LIVE : "
                       "Validée pour correction) → premier statut de closing_statuses. Sans statut "
                       "« prête » : départ au début du dev si anomaly_delay_fallback_to_dev_start, "
                       "sinon exclue.",
             "limites": "Ne compte pas l'attente avant que l'anomalie soit déclarée prête. Anomalie rouverte : "
                        "mesuré jusqu'à la PREMIÈRE fermeture (comme l'Excel de suivi), contrairement au Lead Time.",
             "lecture": "Comparé aux objectifs par priorité (anomaly_fix_targets_days, en jours de 8 h). Mode de "
                        "calcul commun aux 4 mesures (règle du bilan des temps de passage) : journée ouvrée de 8 h "
                        "(anomaly_working_hours, 09:00-17:00). Même jour ouvré : heures dans l'horaire / 8. Plusieurs "
                        "jours : jours ouvrés = heures dans l'horaire des jours ouvrés / 8 ; jours calendaires = durée "
                        "réelle / 24. RÉENTRÉE (au moins 2 entrées dans le statut « prête » ou dans le statut de "
                        "livraison, entre les bornes) : les séjours dans les statuts d'analyse "
                        "(anomaly_reentry_excluded_statuses) sont retirés, chaque période restante mesurée puis "
                        "additionnée ; sans réentrée, toute la période compte. Heure locale, changement d'heure non "
                        "compté."},
            {"nom": "Délai depuis la priorité (j)",
             "definition": "Délai de correction compté depuis que l'anomalie est devenue urgente.",
             "calcul": "Le PLUS COURT des deux délais : depuis « prête » et depuis la dernière ENTRÉE en priorité "
                       "urgente (d'une priorité hors anomaly_urgent_priorities vers High / Highest) avant la fin "
                       "(départ = le plus tardif des deux). High -> Highest ne relance pas le délai ; un passage en "
                       "priorité après la fermeture / livraison est ignoré.",
             "limites": "Sans passage urgent, identique au délai de correction.",
             "lecture": "Montre la réactivité une fois l'urgence décidée."},
            {"nom": "Prête → livraison et depuis la priorité → livraison (j)",
             "definition": "Mêmes départs, jusqu'à la LIVRAISON plutôt que la fin.",
             "calcul": "Arrivée = DERNIER passage à un statut de anomaly_delivery_status du projet (LIVE : Livraison ; "
                       "une anomalie relivrée compte jusqu'à la livraison qui a tenu). LIMU : Approuvé.",
             "limites": "Exclut l'attente de mise en production. Par période, une anomalie est rattachée au mois de "
                        "sa livraison, ou de sa RÉSOLUTION Jira (choix « Regrouper par », défaut anomaly_group_by) : "
                        "une vue Structure qui regroupe par « Resolved » donne d'autres moyennes mensuelles pour les "
                        "mêmes délais.",
             "lecture": "Pour comparer à l'Excel : même mesure, même décompte, même regroupement."},
            {"nom": "Backlog, âge du backlog, créées / corrigées",
             "definition": "Anomalies ouvertes, depuis combien de temps, et flux entrant / sortant.",
             "calcul": "Corrigées = premier statut terminé (repli : fermeture). Par environnement via "
                       "environment_field.",
             "limites": "« Non renseigné » si l'environnement n'est pas saisi (voir la complétude).",
             "lecture": "Un solde créées − corrigées positif plusieurs mois de suite fait grossir la "
                        "dette."},
            {"nom": "Anomalies liées, densité de défauts, couverture de test",
             "definition": "Anomalies rattachées à une US / Task, anomalies par story point, part des "
                           "US / Tasks ayant au moins un test Xray lié.",
             "calcul": "Liens Jira defect_link_labels (anomalies) et test_link_labels (tests). Le lien de test est lu "
                       "des deux côtés (le test « tests » la US, ou la US « is tested by » le test) : un test d'un autre "
                       "projet Jira compte même s'il n'est pas chargé. Tableau US -> tests, couverture par projet.",
             "limites": "Ne voit que les liens saisis dans Jira. Une US est couverte dès qu'un test lui est lié, "
                        "quel que soit son résultat ; les résultats d'exécution se lisent à part (section « Résultats "
                        "d'exécution Xray » : dernier résultat de chaque test, API Xray Server / Data Center).",
             "lecture": "Une couverture basse sur les sujets à fort taux d'anomalies est la priorité."},
        ],
    },
    {
        "section": "Accueil et comité mensuel",
        "intro": "Le point d'entrée et la préparation du comité.",
        "items": [
            {"nom": "L'essentiel des 30 derniers jours (Accueil)",
             "definition": "Six chiffres clés et leur évolution : délai de correction (médiane), Cycle Time "
                           "(médiane), efficacité de flux, anomalies ouvertes, jours de livraison, dernier sprint "
                           "clôturé.",
             "calcul": "30 derniers jours comparés aux 30 précédents, sur la sélection (filtres de la barre "
                       "latérale). Délai de correction : anomalies urgentes, mesure anomaly_default_measure. "
                       "Anomalies ouvertes : variation = solde créées - corrigées sur 30 jours. Efficacité de flux : "
                       "travail / (travail + attente) des tickets terminés, hors amont (VSM, page Flux).",
             "limites": "Fenêtre glissante : ne correspond pas exactement à un mois calendaire (voir le comité "
                        "mensuel). Une carte sans ticket concerné sur 30 jours n'est pas affichée. Cartes affichées "
                        "et ordre : clé home_cards de workflow.yaml (toutes par défaut). Bloc repliable, sous les "
                        "signaux « À regarder ».",
             "lecture": "Flèche verte = amélioration ; chaque carte mène à la page de détail."},
            {"nom": "À regarder (signaux de l'Accueil)",
             "definition": "Phrases courtes sur ce qui a bougé ou demande une action, alertes d'abord (6 au plus).",
             "calcul": "Attente d'une étape dont la médiane a au moins doublé (et pris 0,5 j) : tickets terminés "
                       "sur 30 j vs 30 j précédents, 5 tickets au moins de chaque côté. Étapes au-delà de leur "
                       "seuil (vsm_step_alert_days). Anomalies urgentes ouvertes sans changement de statut depuis "
                       "10 jours. Stock qui grossit : créés - terminés sur 30 j d'au moins 5 et 20 %. Tickets "
                       "ouverts plus vieux que le P85 du Lead Time de leur type (tickets terminés sur 6 mois, 10 "
                       "au moins).",
             "limites": "Règles simples sur la sélection : un signal invite à regarder, il ne conclut pas.",
             "lecture": "Chaque signal indique la page où creuser."},
            {"nom": "Comité mensuel",
             "definition": "Chiffres d'un mois comparés au mois précédent, sur le périmètre choisi (mesure, "
                           "priorités, environnements), cas à expliquer et commentaires.",
             "calcul": "Délais rattachés au mois de fin de la mesure ou de résolution Jira. Créées = date de "
                       "création dans le mois, annulées comprises (dont annulées : statut de cancelled_statuses ou "
                       "résolution de cancelled_resolutions, nombre et %). Corrigées = DERNIER passage au statut de "
                       "livraison (anomaly_delivery_status ; à défaut, statut terminé) dans le mois, hors résolution "
                       "d'annulation ; aussi : créées ET corrigées dans le mois, corrigées créées avant. Point "
                       "d'attention : anomalies livrées dans le mois puis relivrées après. Chaîne de valeur : VSM des "
                       "tickets terminés dans le mois, par projet × type, et son historique sur 12 mois "
                       "(efficacité de flux, temps de la chaîne, tickets) ; étapes au-delà de leur seuil d'alerte. Exports : PDF et "
                       "présentation PowerPoint (une diapositive par section, graphiques modifiables). Cas à expliquer = "
                       "anomalies au-delà de Q3 + 1,5 x l'écart interquartile (points isolés d'une boîte à "
                       "moustaches), à défaut les 3 plus longues.",
             "limites": "Les chiffres d'un mois passé peuvent changer (tickets mis à jour, configuration modifiée) : "
                        "figez-les au moment du comité ; la page signale ensuite ce qui a bougé.",
             "lecture": "Commentaires et photos figées sont enregistrés dans le dossier des données (profil). "
                        "L'historique montre 12 mois recalculés et, en croix, les chiffres figés lors des comités : un "
                        "écart signale des tickets modifiés après coup."},
        ],
    },
    {
        "section": "Sprint et prévisions",
        "intro": "Pages Sprint, Versions et Prévisions.",
        "items": [
            {"nom": "Vélocité",
             "definition": "Story points (ou tickets) terminés par sprint.",
             "calcul": "Story points (story_points_field) des tickets présents dans le sprint À SA FIN "
                       "(historique du champ Sprint) et dans un statut de closing_statuses à cette date "
                       "(clôture, sinon fin prévue). Sprint en cours : situation actuelle.",
             "limites": "Appartenance au sprint reconstruite depuis l'historique du champ Sprint (un "
                        "ticket retiré avant la fin ne compte pas). Dépend de la saisie des story points ; "
                        "non comparable entre équipes.",
             "lecture": "Pour planifier SA propre équipe, jamais pour comparer des équipes."},
            {"nom": "Célérité",
             "definition": "Production par jour-développeur.",
             "calcul": "Points (ou tickets) terminés ÷ jours-développeur saisis à la main (page Sprint).",
             "limites": "Sans jours-dev saisis, pas de célérité ; une saisie oubliée fausse les dates "
                        "estimées des versions.",
             "lecture": "Neutralise les variations d'effectif (congés, arrivées)."},
            {"nom": "Prévisions Monte Carlo",
             "definition": "« Combien de tickets d'ici telle date ? » / « Quand aurons-nous fini N "
                           "tickets ? »",
             "calcul": "Milliers de simulations par tirage aléatoire du débit historique.",
             "limites": "Suppose que l'avenir ressemble au passé récent.",
             "lecture": "À 85 % de confiance : « au moins X tickets » ou « en X jours ou moins »."},
        ],
    },
]


GUIDE.append({
    "section": "Lire les graphiques",
    "intro": "Repères de lecture pour les graphiques de distribution.",
    "items": [
        {"nom": "Boîte à moustaches",
         "definition": "Résumé de la distribution d'un délai : où se situe la majorité des tickets et lesquels "
                       "sortent du lot.",
         "calcul": "Boîte = du 1er quartile (25 % des tickets font moins) au 3e quartile (75 %) ; trait = médiane ; "
                   "moustaches = valeurs les plus éloignées dans 1,5 fois la hauteur de la boîte ; points au-delà = "
                   "tickets atypiques.",
         "limites": "Avec peu de tickets (moins d'une dizaine), la boîte est peu significative : regardez plutôt les "
                    "points un par un.",
         "lecture": "Comparez les médianes (traits) entre catégories, puis la hauteur des boîtes : une boîte haute "
                    "signale des délais imprévisibles. Les points atypiques sont les premiers tickets à examiner."},
    ],
})


def dora_section() -> Dict[str, object]:
    return {
        "section": "Indicateurs DORA approchés (page DORA)",
        "intro": "Jira ne voit ni les déploiements ni les incidents de production : seule la fréquence "
                 "de livraison reçoit un palier DORA (Elite / High / Medium / Low).",
        "items": [
            {"nom": f"{spec['libelle']} (≈ {spec['dora']})",
             "definition": f"Approximation de « {spec['dora']} » calculée à partir de Jira.",
             "calcul": spec["explication"],
             "limites": "Palier DORA affiché." if spec["comparable"] else "Pas de palier DORA : mesure non "
                                                                          "comparable aux repères publiés.",
             "lecture": "Suivre la tendance dans le temps."}
            for spec in INDICATORS.values()
        ],
    }


def full_guide() -> List[Dict[str, object]]:
    return GUIDE + [dora_section()]


def guide_markdown(app_name: str = "Jira Analytics") -> str:
    lines = [f"# {app_name} : guide des indicateurs", ""]
    for section in full_guide():
        lines += [f"## {section['section']}", "", str(section["intro"]), ""]
        for item in section["items"]:  # type: ignore[union-attr]
            lines += [
                f"### {item['nom']}", "",
                f"- **Définition** : {item['definition']}",
                f"- **Calcul** : {item['calcul']}",
                f"- **Limites** : {item['limites']}",
                f"- **Bonne lecture** : {item['lecture']}",
                "",
            ]
    return "\n".join(lines)
