# 🌤️ STATION-METEO

> Station météo embarquée collectant des données environnementales en temps réel et les affichant sous forme de graphiques interactifs depuis n'importe quel navigateur web sur le réseau local.

**Auteur :** GENDRY Eloi
**Date :** Avril 2025
**Type :** Projet personnel, réalisé en totale autonomie

---

## 📋 Présentation

Ce projet combine un microcontrôleur Arduino, une communication Bluetooth Low Energy (BLE), un serveur Python sur Raspberry Pi et une interface web dynamique pour former une station météo complète et autonome.

---

## 🔧 Matériel utilisé

| Composant | Rôle |
|---|---|
| Arduino UNO R4 + kit de capteurs | Acquisition des données (température, humidité, pression) |
| Raspberry Pi 3 | Serveur local (collecte, stockage, exposition web) |

---

## 🏗️ Architecture du système
```
[Capteurs I2C]
     │
[Arduino UNO R4]  ──── BLE ────  [Raspberry Pi 3]
  ReceiverLocalBT.ino              │
                           ┌───────┴────────┐
                    ReceiverLocalBT.py    server.py
                    (collecte → CSV)    (API Flask)
                                              │
                                         [index.html]
                                      (navigateur web)
```

---

## ⚙️ Fonctionnement

### Arduino (`ReceiverLocalBT.ino`)
- Initialise les capteurs via le protocole **I2C**
- Expose les données via **BLE** avec 5 caractéristiques UUID distinctes :
  - Température, Humidité, Pression, Compteur de mesures, Signal de démarrage
- Reste en veille BLE jusqu'à réception d'un signal d'activation
- Envoie une mesure toutes les **10 secondes**
- Affiche chaque mesure en temps réel sur l'**écran OLED** intégré

### Collecte des données (`ReceiverLocalBT.py`)
- Utilise la bibliothèque **bleak** pour la connexion BLE avec l'Arduino
- S'abonne aux notifications BLE et reconstruit chaque mesure complète
- Écrit chaque triplet de valeurs horodatées dans **`ReceiverLocalBT.csv`**
- Le Raspberry Pi est administré **entièrement en SSH**

### Serveur web (`server.py`)
- Basé sur **Flask**, port `5000`, deux routes :
  - `GET /latest` → dernière mesure en JSON
  - `GET /history/<n>` → les *n* dernières lignes du CSV
- En-tête **CORS** configuré pour les requêtes navigateur

### Interface web (`index.html`)
- Interroge `server.py` toutes les **10 secondes** via `fetch`
- Affiche les valeurs en temps réel dans des cartes d'affichage
- Trace trois **graphiques dynamiques** avec **Chart.js**
- Fenêtre temporelle : `15 min` · `1 h` · `6 h` · `1 jour` · `1 semaine`

---

## 📁 Structure du projet
```
STATION-METEO/
├── ReceiverLocalBT.ino   # Programme Arduino (C++)
├── ReceiverLocalBT.py    # Script de collecte BLE (Python)
├── ReceiverLocalBT.csv   # Base de données des mesures
├── server.py             # Serveur Flask (Python)
└── index.html            # Interface web (HTML/JS/Chart.js)
```

---

## 🚀 Lancement

### 1. Flasher l'Arduino
Téléverser `ReceiverLocalBT.ino` sur l'Arduino UNO R4 depuis l'IDE Arduino.

### 2. Lancer la collecte sur le Raspberry Pi (via SSH)
```bash
python3 ReceiverLocalBT.py
```

### 3. Lancer le serveur Flask
```bash
python3 server.py
```

### 4. Ouvrir l'interface web
Ouvrir `index.html` dans un navigateur sur le même réseau local.

---

## 🛠️ Stack technique

| Couche | Technologie |
|---|---|
| Embarqué | C++, protocole I2C, BLE |
| Communication | Bluetooth Low Energy |
| Backend | Python 3, `bleak`, Flask |
| Stockage | CSV local |
| Frontend | HTML, JavaScript, Chart.js |
| Système | Raspberry Pi OS Lite, SSH |