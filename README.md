# Lecteur P1 ESPHome pour compteur communicant ORES (Wallonie)

Un ESP32 branché sur le port P1 du compteur électrique communicant, qui envoie la consommation à Home Assistant toutes les secondes : prélèvement et injection en heures pleines et creuses, puissance instantanée, tension, courant et tarif en cours.

Testé sur un compteur Landis+Gyr d'ORES (version P1 `50221`), avec une Wemos D1 Mini ESP32 alimentée par le port P1 lui-même.

## Matériel

- Une **Wemos D1 Mini ESP32** (ou une autre carte ESP32 en adaptant la broche RX).
- Un **câble RJ12 6 fils** (6P6C) : une fiche va dans le compteur, l'autre bout est coupé et soudé sur la carte.
- Une **résistance de 4,7 kΩ**.
- Le **port P1 activé** par ORES : il est désactivé par défaut et l'activation se demande à ORES.

## Câblage

![Quoi souder où](docs/cablage.png)

Le trajet de chaque fil, de la fiche RJ12 jusqu'aux pastilles de la carte :

![Trajet des fils](docs/cablage-fils.png)

Les deux schémas existent aussi en SVG dans `docs/`.

| Fil | Broche P1 | Rôle | Sur la carte |
|---|---|---|---|
| Blanc | 1 | +5 V | soudé au noir, et sur **VCC** pour alimenter la carte par le compteur |
| Noir | 2 | Data Request | soudé au blanc (le compteur envoie ses données en continu) |
| Rouge | 3 | Masse des données | **GND** |
| Vert | 4 | Non utilisé | coupé et isolé |
| Jaune | 5 | Data | **IO16** |
| Bleu | 6 | Masse de l'alimentation | **GND** |

Plus une **résistance de 4,7 kΩ entre IO16 et 3.3V** : la ligne Data du compteur est à collecteur ouvert, et la résistance interne de l'ESP32 est trop faible pour que les messages passent proprement.

Avant de souder, vérifie le sens du câble : fiche branchée sur le port P1 activé, multimètre + sur le blanc et − sur le bleu, tu dois lire +5 V. Si tu lis −5 V, l'ordre des couleurs est inversé.

Attention :

- Ne relie jamais la ligne Data au 5 V : les entrées de l'ESP32 ne le supportent pas.
- Quand le blanc est soudé sur VCC, ne branche plus l'USB pendant que la carte est sur le compteur. Les mises à jour se font par Wi-Fi.
- Le port P1 fournit environ 250 mA. Si la carte redémarre en boucle, ajoute un condensateur de 470 à 1000 µF entre VCC et GND. La configuration réduit déjà la puissance d'émission Wi-Fi.

## Installation

1. Copie `secrets.example.yaml` en `secrets.yaml` et remplis tes valeurs (Wi-Fi, clé API, mots de passe).
2. Compile et flashe en USB la première fois, carte débranchée du compteur :
   ```
   esphome run compteur-p1.yaml
   ```
3. Les fois suivantes, par Wi-Fi : `esphome run compteur-p1.yaml --device <adresse IP de la carte>`.
4. Dans Home Assistant, ajoute l'appareil ESPHome avec la clé API de ton `secrets.yaml`.

Utilise une version d'ESPHome proche de celle de ton Home Assistant. Un firmware compilé avec une version d'ESPHome nettement plus récente que Home Assistant peut ne faire apparaître qu'une partie des capteurs.

Sous Windows, compile depuis PowerShell plutôt que depuis Git Bash : l'installation d'ESP-IDF refuse les environnements MSys/Mingw.

## Dans Home Assistant

- En Belgique, le **tarif 1 correspond aux heures pleines** et le **tarif 2 aux heures creuses**.
- Tableau Énergie : « Prélevé heures pleines » et « Prélevé heures creuses » en consommation réseau, les deux « Injecté » en retour au réseau, « Puissance prélevée » en puissance du réseau.
- Depuis 2026, en Wallonie, les heures creuses du bihoraire sont de 11 h à 17 h et de 22 h à 7 h, tous les jours.

## Dépannage

- **Rien dans les logs** : le port P1 n'est pas activé (0 V entre le blanc et le bleu), ou la ligne Data n'est pas sur la bonne broche.
- **Le début des messages arrive mais rien n'est décodé** : vérifie la résistance de 4,7 kΩ entre IO16 et 3.3V, puis essaie `rx_buffer_size` et `max_telegram_length` à 4096.

## Licence

MIT
