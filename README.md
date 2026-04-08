# Yearbook Generator

## Description

Ce projet est une application Python qui génère des yearbooks (annuaires scolaires) à partir de données d'étudiants, de photos et de citations. L'application utilise une interface graphique pour faciliter la génération.

## Fonctionnalités

- Interface graphique utilisateur (GUI) avec Tkinter
- Traitement des données CSV des étudiants
- Génération d'images et de PDF pour le yearbook
- Support pour les citations personnalisées
- Floutage optionnel des photos

## Installation

1. Clonez ce dépôt :
   ```
   git clone <url-du-depot>
   cd Projet_yearbook
   ```

2. Créez un environnement virtuel :
   ```
   python -m venv .venv
   ```

3. Activez l'environnement virtuel :
   - Sur Windows : `.venv\Scripts\activate`
   - Sur macOS/Linux : `source .venv/bin/activate`

4. Installez les dépendances :
   ```
   pip install -r requirements.txt
   ```

## Utilisation

### Via l'interface graphique
Lancez l'application GUI :
```
python yearbook_gui.py
```

### Via la ligne de commande
Vous pouvez également utiliser les scripts directement :
```
python main.py
```
ou
```
python yearbook_generator.py
```

## Structure du projet

- `main.py` : Script principal pour le traitement des données
- `yearbook_gui.py` : Interface graphique
- `yearbook_generator.py` : Logique de génération du yearbook
- `image_utils.py` : Utilitaires pour le traitement d'images
- `data/` : Dossier contenant les données (CSV, images, citations)
- `ressources/` : Ressources supplémentaires (couleurs, etc.)
- `diag_out/` : Dossier de sortie pour les diagnostics

## Prérequis

- Python 3.6+
- Bibliothèques : Pillow (PIL)

## Licence

[Ajoutez ici la licence si applicable]

## Contributeurs

[Ajoutez les contributeurs ici]