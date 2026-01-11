# Learn2Slither  
## Apprentissage par renforcement

**Résumé :** Un serpent qui apprend à se comporter dans un environnement par essai-erreur.  
**Version :** 1.00

---

## Sommaire

I. Avant-propos — 2  
II. Introduction — 3  
III. Règles générales — 4  
IV. Partie obligatoire — 5  
IV.1 Partie 1 : Environnement / Plateau — 5  
IV.2 Partie 2 : État — 7  
IV.3 Partie 3 : Action — 8  
IV.4 Partie 4 : Récompenses — 9  
IV.5 Partie 5 : Q-learning — 10  
IV.6 Partie 6 : Structure technique — 12  
V. Rendu et évaluation par les pairs — 13  
VI. Partie bonus — 15

---

# Chapitre I — Avant-propos

Dans les replis mystérieux de l’espace-temps, là où les étoiles fredonnent des mélodies absurdes et où les planètes organisent des rencontres inattendues, il existe un coin singulier de l’univers connu sous le nom de **« la Galaxie des Serpents »**. Ce secteur interstellaire est célèbre pour ses serpents extraterrestres, débattant avec de profondes nuances philosophiques tout en s’enroulant avec grâce autour d’astéroïdes dérivants dans le vide.

Les serpents de la Galaxie des Serpents, dont les écailles irisées sont imprégnées de questions existentielles, se rassemblent en spirales cosmiques pour discuter des grands mystères de la vie, de l’univers, et de tout le reste entre deux boucles serpentines. Leur langue sifflante est une étrange symphonie de pensées ophidiennes, évoquant des concepts tordus et des idées aussi insaisissables qu’un astéroïde glissant entre les doigts.

Certains prétendent que ces serpents de l’espace sont les gardiens de secrets cosmiques, tandis que d’autres murmurent qu’ils sont de sages érudits d’une dimension serpentine parallèle. Quoi qu’il en soit, la Galaxie des Serpents demeure un lieu mystérieux où les serpents, forts de leur sagesse sinueuse, continuent de débattre des grandes questions de l’existence, en enroulant leurs pensées autour de chaque énigme cosmique avec une élégance qui pourrait défier la logique même de l’univers.

> Douglas Adams, *Le Restaurant au bout de l’Univers*

---

# Chapitre II — Introduction

Ce projet est un projet d’intelligence artificielle portant sur l’apprentissage par renforcement.

L’**apprentissage par renforcement (Reinforcement Learning, RL)** se situe à l’avant-garde de l’intelligence artificielle : il s’agit d’un paradigme où des agents intelligents apprennent des stratégies optimales de prise de décision en interagissant avec leur environnement. Contrairement aux approches de programmation traditionnelles, le RL permet aux machines d’apprendre par essai-erreur, en affinant continuellement leur comportement grâce à des retours sous forme de récompenses ou de punitions.

Dans ce projet, vous allez créer un **serpent** se déplaçant sur un **plateau**, contrôlé par un **agent intelligent**. Le plateau et l’agent suivent des règles et contraintes spécifiques détaillées ci-dessous.  
Lisez attentivement tout le sujet avant de commencer : il serait dommage de créer le plateau sans tenir compte des règles applicables à l’agent.

L’agent contrôlant le serpent implémentera un apprentissage par renforcement pour faire ses choix.  
Chaque décision de l’agent génère un retour positif ou négatif du plateau.  
L’agent s’adapte alors pour maximiser les récompenses au fil du temps — comme le font les humains ou les animaux par expérience.

---

# Chapitre III — Règles générales

Vous pouvez soit utiliser directement un ordinateur dans votre cluster préféré, soit une machine virtuelle.

### Machine virtuelle :
- Choisissez le système d’exploitation que vous voulez.  
- Installez tous les logiciels nécessaires pour réaliser le projet.

### Ordinateur du campus :
- Vérifiez que les outils requis sont installés ou que vous pouvez les installer localement.  
- Assurez-vous d’avoir assez d’espace disque (utilisez le *goinfre* si disponible).  
- Tout doit être installé avant l’évaluation.

### Autres règles :
- Votre programme ne doit pas quitter inopinément. Si c’est le cas, votre projet sera noté **0**.  
- Seul le contenu de votre dépôt **Git** sera noté.  
- Vous pouvez utiliser n’importe quel langage, mais **Python** est recommandé.  
  - `pip install flake8`  
  - `alias norminette_python=flake8`

> Bon entraînement de serpent !

---

# Chapitre IV — Partie obligatoire

## IV.1 — Environnement / Plateau

L’environnement du serpent est représenté par un plateau.  
**Règles :**
- Taille : 10 × 10 cellules  
- 2 pommes vertes placées aléatoirement  
- 1 pomme rouge placée aléatoirement  
- Le serpent démarre avec 3 cellules contiguës, position aléatoire  
- Collision murale ou avec soi-même → **Game Over**  
- Pomme verte mangée → +1 longueur, nouvelle pomme verte  
- Pomme rouge mangée → -1 longueur, nouvelle pomme rouge  
- Longueur = 0 → **Game Over**

### Sessions d’entraînement
Un agent non entraîné échouera rapidement.  
Il faut des **centaines ou milliers de sessions** pour apprendre.  
Le programme doit permettre de définir le nombre de sessions via un paramètre CLI.

### Interface graphique
Le plateau doit être affiché graphiquement.  
Une vitesse « lisible » et un **mode pas-à-pas** doivent être disponibles.

**Légende :**
- 🟩 Pomme verte  
- 🟥 Pomme rouge  
- 🟦 Serpent

---

## IV.2 — État

### Vision du serpent
Le serpent ne voit que dans les **4 directions** à partir de sa tête.

**Lettres de la vue :**
- `W` : mur  
- `H` : tête  
- `S` : corps  
- `G` : pomme verte  
- `R` : pomme rouge  
- `0` : vide  

> ⚠️ Vous ne pouvez fournir à l’agent que les informations visibles par le serpent.  
> Donner plus d’informations entraîne une pénalité de **–42**.

---

## IV.3 — Action

L’agent peut exécuter **4 actions** : `UP`, `LEFT`, `DOWN`, `RIGHT`.  
Il doit se baser uniquement sur la **vision du serpent**.  
Aucune autre information du plateau n’est autorisée.

> ℹ️ Le plateau est affiché dans une fenêtre,  
> tandis que la vision et l’action de l’agent apparaissent dans le terminal.

---

## IV.4 — Récompenses

L’objectif : atteindre une **longueur ≥ 10** et survivre le plus longtemps possible.

**Exemples de récompenses :**
- 🍏 Pomme verte : positive  
- 🍎 Pomme rouge : négative  
- Rien mangé : petite négative  
- Collision / fin de partie : forte négative

Chaque récompense ajuste la probabilité que l’agent répète ou évite cette action dans une situation similaire.

---

## IV.5 — Q-Learning

Implémentez une **fonction Q** pour évaluer la qualité d’une action dans un état donné.  
Deux approches possibles :
- Table de Q-valeurs  
- Réseau de neurones  

> ❌ Aucun autre modèle n’est autorisé (note = 0 sinon).

### Mise à jour
La fonction Q est mise à jour selon les récompenses reçues après chaque action.

### Exploration vs exploitation
L’agent doit parfois **explorer** (agir aléatoirement) pour découvrir de meilleures actions.

### Apprentissage itératif
L’agent répète le cycle :
1. agit  
2. reçoit une récompense  
3. met à jour Q  
4. recommence avec une nouvelle session

### Sauvegarde et chargement de modèles
Les Q-valeurs peuvent être **exportées/importées** dans un fichier pour sauvegarder l’état d’apprentissage.  
Plusieurs modèles doivent être disponibles dans le dépôt.

### Mode sans apprentissage
Option pour désactiver l’apprentissage et tester un modèle sans l’altérer.

> 💡 Pendant l’entraînement, vous pouvez désactiver l’affichage graphique et le terminal pour accélérer le processus.

---

## IV.6 — Structure technique

Votre programme doit être **modulaire**, selon le schéma :

```text
┌──────────────┐
│ Environnement│
└──────┬───────┘
       │
       ▼
  ┌───────────┐
  │  Agent    │
  └────┬──────┘
       │
       ▼
  ┌───────────┐
  │Interpréteur│
  └───────────┘
```

---

# Chapitre V — Rendu et évaluation par les pairs

Soumettez votre travail via votre dépôt Git.  
Seul le contenu du dépôt sera évalué.

### Dossier requis :
Un dossier `models/` contenant vos modèles sauvegardés (ex. `.txt`), entraînés avec différentes durées.

> ⚠️ L’entraînement peut être long — préparez plusieurs modèles.

### Exemple :
```bash
$> ./snake -sessions 10 -save models/10sess.txt -visual off
...
Game over, max length = 4, max duration = 17
Save learning state in models/10sess.txt
```

Vous devez avoir **au moins trois modèles** :
- entraînés avec **1**, **10**, et **100** sessions.

### Test sans apprentissage :
```bash
$> ./snake -visual on -load models/100sess.txt -sessions 10 -dontlearn -step-by-step
Load trained model from models/100sess.txt
...
Game over, max length = 7, max duration = 32
```

🎯 **Objectif :**
- Serpent d’une longueur ≥ 10  
- Longue durée de vie  
- Nombreuses sessions d’entraînement

Exemple supplémentaire :
```bash
$> ./snake -visual on -load models/1000sess.txt
...
Game over, max length = 12, max duration = 55
```

---

# Chapitre VI — Partie bonus

Les bonus ne sont pris en compte que si toutes les parties obligatoires sont correctes.

### Bonus possibles :
- Atteindre une plus grande longueur (15, 20, 25, 30, 35).  
- Créer une interface visuellement attrayante (menu, statistiques, etc.).  
- Rendre la taille du plateau paramétrable tout en réutilisant les mêmes modèles.

---
