# 🛡️ SecureShield - Scanner de Sécurité Python

**SecureShield** est une suite de sécurité et un scanner d'antivirus de bureau premium développé en Python. Doté d'une interface graphique moderne inspirée des meilleurs logiciels du marché (Malwarebytes, Bitdefender, Kaspersky), il combine plusieurs moteurs d'analyse statiques, comportementaux et d'intelligence artificielle pour identifier et neutraliser les menaces sur votre système.

---

## 🚀 Fonctionnalités Clés

1. **Moteurs d'Analyse Multi-Couches** :
   - **Analyse de Signatures** : Recherche de correspondances de hashs de fichiers malveillants stockés dans une base de données SQLite locale.
   - **Moteur YARA** : Analyse heuristique et détection avancée de motifs suspects via des règles YARA personnalisées.
   - **Intelligence Artificielle & Heuristique** : Utilisation d'un classifieur prédictif d'apprentissage automatique (Machine Learning) pour évaluer la probabilité de malveillance des fichiers exécutables (PE).
   - **Analyseur de Scripts** : Détection des charges utiles obscurcies, des injections de mémoire et des berceaux de téléchargement PowerShell dans les fichiers `.py`, `.ps1`, `.bat`, `.vbs`, etc.
   - **Scanners Spécifiques** : Modules dédiés pour les fichiers PDF, les archives compressées (extraction sécurisée et analyse récursive) et l'intégration VirusTotal.
   - **Scanner système** : Analyse des processus actifs en mémoire et des clés de registre de démarrage (persistance).

2. **Interface Graphique Premium (GUI)** :
   - Interface réactive sombre (Dark Mode) développée avec **CustomTkinter**.
   - Vue principale défilable (Scrollable) évitant tout problème d'affichage sur les petits écrans.
   - Graphiques de distribution des menaces et barre d'indice d'intégrité dynamique.
   - Widgets de surveillance des ressources système (CPU et RAM) mis à jour en temps réel.
   - Badges d'alerte couleur textuels (sans dépendance à des polices d'émojis système parfois défectueuses).

3. **Protection en Temps Réel** :
   - Surveillance en arrière-plan du répertoire utilisateur via un observateur de fichiers (`watchdog`) pour bloquer immédiatement les fichiers modifiés ou ajoutés.

4. **Gestion de la Quarantaine** :
   - Isolement sécurisé des menaces détectées dans un dossier chiffré, archivage en base de données avec possibilité de restauration ou de suppression définitive.
   - Simulateur de bac à sable dynamique (Sandbox) dans le cloud pour émuler le comportement d'un fichier suspect.

5. **Historique & Rapports Interactifs** :
   - Génération de rapports détaillés aux formats **JSON** et **HTML**.
   - Onglet d'historique dédié permettant d'ouvrir le rapport HTML interactif directement dans votre navigateur web par défaut en un clic.

6. **Bouton d'Arrêt d'Urgence** :
   - Possibilité d'arrêter ou d'annuler une analyse en cours à tout moment (Smart Scan sur le tableau de bord ou scans spécifiques) grâce à des drapeaux de synchronisation thread-safe.

---

## 📐 Architecture et Fonctionnement

L'application repose sur le modèle de conception **MVC (Modèle-Vue-Contrôleur)** adapté pour les applications de bureau asynchrones :

```mermaid
graph TD
    A[main.py Controller] --> B[MainWindow GUI]
    B --> C[Pages: Dashboard, Scan, Quarantine, Reports, Tools]
    A --> D[Scanners Engine]
    D --> D1[YARA Engine]
    D --> D2[AI Predictor]
    D --> D3[Signature DB]
    D --> D4[Script Analyzer]
    A --> E[Quarantine Manager]
    A --> F[Reporter HTML/JSON]
    C -->|Bouton Stop| A
```

- **Thread-Safety** : Les analyses de fichiers s'exécutent dans des threads d'arrière-plan daemonisés pour ne pas bloquer l'interface graphique. Les mises à jour visuelles (barres de progression, consoles de logs) sont planifiées de manière sécurisée sur la boucle principale de Tkinter via la méthode `self.after(0, ...)` après validation de l'existence des widgets avec `winfo_exists()`.

---

## 📂 Structure du Projet

```text
securityscanner/
├── main.py                  # Contrôleur principal et point d'entrée de l'application
├── config.py                # Configurations globales (chemils, seuils, extensions supportées)
├── database/                # Bases de données SQLite (signatures, quarantaine, whitelist)
├── scanners/                # Modules de détection individuels
│   ├── __init__.py          # Export des classes de scan
│   ├── signature.py         # Moteur de signatures de hashs
│   ├── yara_scanner.py      # Module de détection YARA
│   ├── script_scanner.py    # Détecteur de scripts suspects (PS1, BAT, Python...)
│   ├── pe_analyzer.py       # Analyse statique des fichiers PE (EXE/DLL)
│   ├── process.py           # Scanner des processus en mémoire
│   ├── startup.py           # Scanner des entrées de persistance au démarrage
│   ├── pdf_scanner.py       # Analyseur de vulnérabilités PDF
│   ├── archive.py           # Module d'extraction et d'analyse des archives zip/tar
│   ├── network_scanner.py   # Moniteur réseau basique
│   ├── usb_scanner.py       # Détection et scan des clés USB branchées
│   └── virustotal.py        # Vérification API VirusTotal (optionnel)
├── gui/                     # Interface utilisateur (CustomTkinter)
│   ├── main_window.py       # Fenêtre principale et routage des pages
│   ├── dashboard.py         # Tableau de bord défilable avec statut et pipeline
│   ├── scan_page.py         # Sélection de scan (Smart, Full, USB...) et console
│   ├── quarantine_page.py   # Gestion de la quarantaine et sandbox
│   ├── reports_page.py      # Tableau de bord d'intégrité et liste des rapports
│   ├── tools_page.py        # Outils système (processus, démarrage)
│   └── update_page.py       # Page de mise à jour des signatures de virus
├── ai/                      # Module IA (modèle de prédiction RandomForest/TF)
├── quarantine/              # Dossier de stockage physique des fichiers isolés
├── reports/                 # Rapports d'analyse générés (JSON & HTML)
├── rules/                   # Fichiers de signatures de règles YARA (.yar)
├── utils/                   # Utilitaires (générateur de rapports, logs, scheduler)
└── requirements.txt         # Dépendances Python requises
```

---

## 🛠️ Technologies Utilisées

- **Python 3.12+**
- **CustomTkinter** : Rendu de l'interface graphique moderne et sombre.
- **SQLite3** : Base de données légère pour les signatures, la whitelist et le registre de quarantaine.
- **YARA-Python** : Intégration du moteur d'analyse de règles YARA.
- **psutil** : Lecture en temps réel de la charge CPU/RAM et des processus en cours d'exécution.
- **watchdog** : Surveillance asynchrone des répertoires de fichiers.

---

## 💾 Installation et Configuration

### Prérequis
Assurez-vous d'avoir Python 3.12 (ou une version supérieure) installé sur votre système Windows.

### Étapes d'installation

1. **Ouvrir un terminal** (PowerShell ou Invite de commandes) dans le dossier du projet :
   ```powershell
   cd c:\Users\USER\Documents\securityscanner
   ```

2. **Créer l'environnement virtuel** Python (si ce n'est pas déjà fait) :
   ```powershell
   python -m venv venv
   ```

3. **Activer l'environnement virtuel** :
   - Sur PowerShell :
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - Sur l'Invite de commandes (CMD) :
     ```cmd
     .\venv\Scripts\activate.bat
     ```

4. **Installer les dépendances** requises :
   ```powershell
   pip install -r requirements.txt
   ```

---

## ⚙️ Commandes de Lancement

Pour lancer l'application avec l'environnement virtuel actif, utilisez simplement la commande suivante dans la racine du projet :

```powershell
python main.py
```

Si vous souhaitez exécuter le script directement sans activer manuellement l'environnement au préalable, vous pouvez appeler directement l'interpréteur de l'environnement virtuel :

```powershell
.\venv\Scripts\python.exe main.py
```
