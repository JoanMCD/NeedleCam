<img src="icon.png" width="96" align="right" alt="NeedleCam">

# NeedleCam

[English](README.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Français** · [Русский](README.ru.md) · [Polski](README.pl.md)

Visionneuse pour caméras aiguille Wi-Fi bon marché sous Windows et Linux (macOS expérimental), conçue pour l'inspection en électronique : soudures, connecteurs, zones sous les composants. Sans téléphone, sans appli, sans cloud.

**[⬇ Télécharger NeedleCam: Windows (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam-Windows.zip)** · **[Linux, macOS (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam.zip)** – décompresser, puis démarrer comme indiqué ci-dessous

## À quoi ça sert
| Lire les petits marquages des composants | Chercher les ponts de soudure entre les broches d'un CI | Regarder sous les composants |
|:-:|:-:|:-:|
| <img src="bilder/foto_beschriftung_1.jpg" width="270" alt="Lire les petits marquages des composants"> | <img src="bilder/foto_pins_1.jpg" width="270" alt="Chercher les ponts de soudure entre les broches d'un CI"> | <img src="bilder/foto_darunter_1.jpg" width="270" alt="Regarder sous les composants"> |
| <img src="bilder/foto_beschriftung_2.jpg" width="270" alt="Lire les petits marquages des composants"> | <img src="bilder/foto_pins_2.jpg" width="270" alt="Chercher les ponts de soudure entre les broches d'un CI"> | <img src="bilder/foto_darunter_2.jpg" width="270" alt="Regarder sous les composants"> |

<sub>Photos originales prises avec la caméra, non retouchées, 640 × 480 pixels.</sub>

![NeedleCam](bilder/fr.png)

<img src="bilder/fr_neu.png" width="420" alt=""> <img src="bilder/fr_einstellungen.png" width="380" alt="">

## Caméras compatibles
Caméras Wi-Fi avec la puce **Taixin TXW810** dont le réseau s'appelle `softish-xxxxxx`. Elles sont généralement vendues comme caméras auriculaires avec l'appli « EarVision ». Testé avec deux caméras (firmware 111 et 125). Le même matériel sous un autre nom devrait être reconnu, mais cela n'a pas été testé.

**Ce n'est pas un dispositif médical.** Le logiciel est destiné à l'inspection technique.

## Fonctions
- Trouve la caméra, la réveille par Bluetooth, se connecte seule puis rétablit votre Wi-Fi habituel
- Photo avec la barre d'espace ou un clic dans l'image en direct, son du déclencheur (désactivable), plein écran par double-clic
- Bande des dernières photos, clic droit : pivoter, retourner, renommer, couper, copier, supprimer
- Plusieurs caméras, chacune avec son nom et sa rotation d'image
- Garder l'image droite grâce au capteur de position de la caméra (menu ☰, désactivé par défaut ; peu utile à la verticale vers le bas)
- Photo automatique si l'image est stable 3 secondes, seulement pour un nouveau sujet ; petite flèche indiquant la position du bouton (les deux dans le menu ☰)
- Éteindre la caméra depuis le programme, et sur demande automatiquement si elle ne bouge pas
- Réglage de la lumière et niveau de batterie
- Français, anglais, allemand, espagnol, russe, polonais

## Utilisation
| | |
|---|---|
| Barre d'espace ou clic dans l'image | Prendre une photo |
| Double-clic, Échap | Plein écran, retour |
| Clic / clic droit sur une photo de la bande | L'afficher en grand jusqu'à ce que vous bougiez la caméra, preniez une photo, cliquiez ou appuyiez sur Échap / ouvrir, pivoter, retourner, renommer, couper, copier, supprimer |
| « Pivoter » | Pivote l'image de 90°, enregistré pour chaque caméra |
| « Éteindre caméra » / « Connecter » | Déconnecte la caméra, qui s'éteint seule après environ 3 minutes. Le programme recherche de nouveau la caméra après un clic sur « Connecter » ou de lui-même après 3,5 minutes. |
| ☰ Paramètres: Garder l'image droite | L'image reste droite quand vous tournez la caméra sur son axe. À la verticale vers le bas, le capteur ne connaît pas le haut : mieux vaut le désactiver. |
| ☰ Paramètres: Flèche d'orientation | Flèche en haut à droite : indique où pointe le bouton de la caméra |
| ☰ Paramètres: Éteindre si immobile | Déconnecte la caméra après 2 à 30 minutes sans mouvement (capteur de position). Désactivé par défaut. Peu fiable à la verticale vers le bas, car la valeur du capteur y saute. |
| ☰ Photo automatique | Prend une photo si l'image est stable 3 secondes, puis seulement pour un sujet nettement différent. Désactivée à chaque démarrage. |

## La caméra
- **Bouton :** appuyer environ 2 secondes pour allumer. Si le bouton est en haut, l'image est droite.
- **S'éteint seule** après environ 3 minutes sans connexion à un programme.
- Observé sur nos deux caméras, d'autres modèles peuvent se comporter différemment.

| Voyant | Signification |
|---|---|
| Éteint | La caméra est éteinte |
| Bleu clignotant lent (environ 0,5 s allumé, 0,5 s éteint) | Allumée, attend une connexion |
| Bleu fixe | Connectée |
| Bleu clignotant rapide (environ 0,1 s allumé, 0,1 s éteint) | Batterie presque vide |
| Rouge | En charge. Avec le bleu, il paraît rose : allumée et en charge. |

Toutes les modifications : [CHANGELOG](CHANGELOG.md) (en anglais)

## Prérequis
- **Windows** 10 (1903 ou plus récent) ou 11, 64 bits, avec [Python](https://www.python.org/downloads/windows/) 3.10+ et le lanceur `py`
- **Linux** avec NetworkManager, BlueZ, `iw` et Python 3.10+. Debian/Ubuntu/Mint : `sudo apt install python3-venv iw libxcb-cursor0`
- **macOS** (expérimental, **jamais testé sur un vrai Mac**) avec Python 3.10+. Autorisez l'accès au Bluetooth et au réseau local.
- Wi-Fi et Bluetooth. Un câble réseau est recommandé : sans lui, l'ordinateur est hors ligne pendant la diffusion (le programme demande avant).

## Démarrage
Windows : double-cliquez sur `start.bat`. Linux : `./start.sh`. macOS : `start.command`. Le premier démarrage télécharge les paquets Python et, sous Windows et Linux, crée une icône sur le bureau. Ne déplacez plus le dossier ensuite.

Appuyez environ 2 secondes sur le bouton de la caméra et confirmez la nouvelle caméra une fois. Inutile de connaître son nom : si vous venez de l'allumer, c'est la vôtre.

## En cas de problème
- **La caméra n'accepte qu'un seul appareil.** Fermez l'appli du téléphone et déconnectez les autres ordinateurs. Après une coupure, éteignez puis rallumez la caméra.
- Windows 11 n'affiche la liste Wi-Fi qu'aux programmes autorisés à accéder à la position. Le programme indique où l'activer.
- Le journal se trouve dans `log.txt`, dans le dossier du programme. Il contient l'adresse Wi-Fi de la caméra, qui est aussi son mot de passe.

## Licence
[PolyForm Noncommercial 1.0.0](LICENSE.md) : gratuit pour un usage privé et tout autre usage non commercial, l'usage commercial n'est pas autorisé. Aucun lien avec le fabricant de la caméra ou de l'appli.
