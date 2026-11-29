# Mini-projet n°13 : Horloge logique distribuée (Lamport)

ENSAH – GI-GL – S5 – Mini-Projets SETR – Chapitre 7

## Équipe

| Membre | Rôle | Dossiers principaux |
|---|---|---|
| Salma JAGHOUA | Réseau et processus C : sockets TCP, connexion entre processus, lecture et exécution des scénarios | `src_c/network/`, `src_c/process.*`, `src_c/scenario.*`, `src_c/main.c` |
| Fatima Zohra BENTOUHAMI | Horloges et journal : Lamport, vecteurs, comparaison, détection de causalité, écriture du journal CSV | `src_c/horloges.*`, `src_c/journal.*`, `src_c/hooks.*`, `analyse_python/detection_causalite.py` |
| Omayma OULAD MOUSSA | Visualisation : frise temporelle, comparaison Lamport / vectorielle, tableau de bord | `analyse_python/visualisation_horloges.py`, `dashboard/`, `figures/` |

## Objectif

Synchroniser des événements dans un système distribué sans horloge commune, avec les horloges logiques de Lamport, puis avec les horloges vectorielles (Mattern, Fidge).

Le projet fait communiquer 3 à 5 processus C par sockets TCP. Chaque processus tient ses horloges à jour, écrit un journal CSV, puis Python lit ces journaux pour dessiner les frises, détecter la causalité et comparer les deux types d'horloges.

## Ce que le projet contient

| Exigence de la fiche | Où |
|---|---|
| 3 à 5 processus, sockets TCP | `src_c/network/`, `src_c/process.*` |
| Horloge de Lamport (C ← C+1, envoi, max+1) | `src_c/horloges.*` |
| Horloges vectorielles (Mattern, Fidge) | `src_c/horloges.*` |
| Détection de la causalité et de la concurrence | `analyse_python/detection_causalite.py` |
| Interface graphique (frise, flèches, annotations) | `analyse_python/visualisation_horloges.py`, `dashboard/` |
| Courbes et figures pour plusieurs scénarios | `figures/`, `journaux_reels/`, `scenarios/` |
| Rapport comparatif Lamport / vectorielles | `rapport/plan_rapport.md` |
| Analyse de la complexité spatiale | `rapport/plan_rapport.md` (chapitre 6) |

## Arborescence

```
Horloge-lamport/
├── README.md                 ce fichier
├── Dockerfile                compile et lance les processus C sous Linux
├── lancer.sh                 script lancé dans le conteneur
├── docs/                     fiche, contrats de formats, répartition, théorie, soutenance, checklist
├── src_c/                    processus en C
│   ├── main.c                point d'entrée d'un processus
│   ├── process.c / .h        maillage TCP entre processus
│   ├── scenario.c / .h       lecture et exécution d'un scénario (L, S k, R)
│   ├── hooks.c / .h          lien entre le réseau et les horloges / le journal
│   ├── horloges.c / .h       Lamport et vecteurs
│   ├── journal.c / .h        écriture du journal CSV
│   ├── build.ps1             compilation sous Windows
│   └── network/              sockets TCP (client, serveur, protocole)
├── scenarios/                scénarios de test (fichiers texte)
├── journaux_reels/           journaux CSV produits par de vraies exécutions
├── journaux_exemples/        exemples de journaux écrits à la main
├── analyse_python/           détection de causalité et visualisation (Python, matplotlib)
├── dashboard/                tableau de bord web (Flask)
├── figures/                  frises et comparaisons générées (PNG)
└── rapport/                  plan du rapport et tableaux
```

## Formats (contrat entre les membres)

Les formats du message, du journal et des scénarios sont décrits dans `docs/02_contrats_formats.md`.

- **Journal** : un fichier `log_<numéro>.csv` par processus, avec l'en-tête `pid,type,temps_ms,lamport,vecteur,msg_id,pair`. Le type est `LOCAL`, `ENVOI` ou `RECEPTION`, et le vecteur est écrit avec des points-virgules (ex. `2;1;0`).
- **Scénario** : une ligne par action, `<processus> <action> [destinataire]`, avec `L` (local), `S k` (envoi au processus k) et `R` (réception).
- **Ports** : le processus i écoute sur le port TCP 5000 + i, adresse 127.0.0.1.

## Scénarios

| Fichier | Processus | But |
|---|---|---|
| `chaine_3.txt` | 3 | Chaîne P1 → P2 → P3 : causalité simple |
| `concurrent_3.txt` | 3 | Événements concurrents : montre la limite de Lamport |
| `tous_vers_tous_3.txt` | 3 | Chacun envoie aux deux autres |
| `anneau_5.txt` | 5 | Anneau P1 → P2 → P3 → P4 → P5 → P1 |

Valeurs attendues pour `chaine_3` :

| Événement | Lamport | Vecteur |
|---|---|---|
| P1 local | 1 | [1,0,0] |
| P1 envoie à P2 | 2 | [2,0,0] |
| P2 reçoit | 3 | [2,1,0] |
| P2 envoie à P3 | 4 | [2,2,0] |
| P3 reçoit | 5 | [2,2,1] |

Dans `concurrent_3`, P2 reçoit deux messages dont l'ordre d'arrivée n'est pas déterministe : les deux exécutions (`essai1` et `essai2` dans `journaux_reels/`) sont correctes.

## Utilisation

### 1. Compiler et lancer les processus C (Windows)

Depuis le dossier `src_c` :

```powershell
.\build.ps1
```

Puis, dans trois terminaux (un par processus) :

```powershell
.\process.exe 1 3 ..\scenarios\chaine_3.txt
.\process.exe 2 3 ..\scenarios\chaine_3.txt
.\process.exe 3 3 ..\scenarios\chaine_3.txt
```

Les journaux sont écrits dans `src_c/journaux/`.

### 2. Lancer avec Docker (Linux)

Depuis la racine du dépôt :

```
docker build -t lamport .
docker run --rm lamport chaine_3 3
```

Le premier paramètre est le nom du scénario, le second le nombre de processus.

### 3. Analyser la causalité

Depuis `analyse_python` :

```
python detection_causalite.py ../journaux_reels/concurrent_3_essai1 --paires
```

Le script compte les paires causales, les paires concurrentes et les paires que Lamport ordonne à tort, et vérifie la propriété a → b ⇒ L(a) < L(b).

### 4. Dessiner les frises

Depuis `analyse_python` :

```
python visualisation_horloges.py ../journaux_reels/chaine_3 --png
```

### 5. Tableau de bord

Depuis `dashboard` :

```
.\.venv\Scripts\python.exe app.py
```

Puis ouvrir `http://127.0.0.1:5000`. Le tableau de bord affiche la frise, la comparaison Lamport / vectorielle, la causalité et la liste des événements pour une source choisie (`journaux_reels/...`). Le lancement des processus depuis l'interface demande Docker Desktop.

## Résultats

| Scénario | Événements | Paires | Causales | Concurrentes | Ordonnées à tort par Lamport |
|---|---|---|---|---|---|
| Chaîne 3 | 5 | 10 | 10 | 0 | 0 |
| Concurrent 3 (essai 1) | 7 | 21 | 12 | 9 | 6 |
| Concurrent 3 (essai 2) | 7 | 21 | 12 | 9 | 6 |
| Tous vers tous 3 | 12 | 66 | 31 | 35 | 23 |
| Anneau 5 | 11 | 55 | 55 | 0 | 0 |

Les horloges vectorielles détectent la concurrence que Lamport ne peut pas distinguer : dans « tous vers tous », 23 paires d'événements sans lien causal reçoivent pourtant des valeurs de Lamport différentes. La propriété de Lamport (a → b ⇒ L(a) < L(b)) est vérifiée sur les cinq scénarios.

## Documentation

- `docs/01_fiche_et_exigences.md` : la fiche officielle
- `docs/02_contrats_formats.md` : formats du message, du journal et des scénarios
- `docs/03_repartition_planning.md` : répartition et planning
- `docs/04_theorie_resume.md` : résumé de la théorie
- `docs/05_questions_soutenance.md` : questions probables et réponses
- `docs/06_checklist.md` : liste de suivi
- `rapport/plan_rapport.md` : plan du rapport
