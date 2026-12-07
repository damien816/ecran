# Écran du magasin : affichage dynamique

Page web affichée en continu par l'écran Samsung Smart Signage du magasin Intersport Mont-Saint-Martin (source « Web Browser », page d'accueil = l'adresse GitHub Pages de ce dépôt). Le contenu est géré par Claude : on modifie `playlist.json` (et `media/`), puis on pousse. L'écran relit la playlist toutes les `updateEveryMinutes` minutes, sans rechargement de la page.

Ce dépôt est **public** : n'y mettre que du contenu destiné aux clients du magasin (jamais de prix d'achat, de données clients ni de documents internes).

## Fichiers
- `index.html` : le lecteur (autonome, aucune dépendance externe). Compatible avec le navigateur Tizen 6.5 / 7 (Chromium 85+) : pas de `?.` ni de `??`.
- `playlist.json` : ce qui passe à l'écran.
- `media/` : vidéos MP4 (H.264, 1920 x 1080, sans son, 30 Mo maximum par fichier, idéalement 5 à 20 Mo) et images JPG/PNG.
  - **Obligatoire : MP4 fragmenté.** Le navigateur de l'écran (Tizen 6.5, SamsungBrowser 5.0 / Chrome 85) ne lit pas une vidéo depuis une URL `blob:` ; le lecteur la lui passe par Media Source, ce qui exige un MP4 fragmenté, H.264 niveau 4.1 au plus. Conversion : `ffmpeg -i source.mp4 -an -c:v libx264 -preset veryfast -crf 23 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -profile:v high -level 4.1 -r 25 -movflags frag_keyframe+empty_moov+default_base_moof media/nom.mp4` (ou `-c:v copy` si la source est déjà en H.264 ≤ 4.1). `build.py` ajoute tout seul le `codec` lu dans le fichier. Un film non fragmenté est lu en direct depuis le site (plus de bande passante) ou sauté.
- `fonts/` : Barlow et Barlow Condensed (SIL Open Font License 1.1).

## playlist.json
Champs généraux :
- `version` : à changer à chaque publication (affichée sur la slide de test).
- `player` : version du lecteur attendue. Si elle est plus récente que celle de `index.html` déjà chargé, l'écran recharge la page (au plus une fois par 30 min).
- `updateEveryMinutes` (3 par défaut), `defaultDuration` en secondes (12 par défaut).
- `colors` : couleurs par défaut (`bg`, `ink`, `accent`, `accentInk`, `accent2`).
- `hours` (réglé dans `content/config.json`) : `{"start":"08:45","end":"19:45"}`, écran noir en dehors de ces heures, heure de Paris calculée à partir de l'heure du serveur (l'horloge de l'écran n'intervient pas). Depuis le 03/12/2026, l'écran reste allumé en permanence et c'est la page qui se met en noir la nuit : **ne pas utiliser la minuterie marche/arrêt de l'écran**, dont la mise en marche ne sait pas relancer le Web Browser (l'écran redémarrait sur une autre source). La page se recharge une fois par nuit, seulement si le site répond.
- `videoCacheMB` (300 par défaut) : les vidéos sont gardées en mémoire pour ne pas être retéléchargées à chaque boucle.

Champs de chaque élément de `items` :
- `type` : `video`, `image`, `promo`, `message`, `ambiance`, `test`, `list` (lecteur 1.5).
- `duration` (s) ; pour une vidéo, elle passe en entier, `loops` fois (1 par défaut), sauf si `duration` est fixé.
  Toujours donner une `duration` aux vidéos (durée du film + 3 s) : c'est la limite si le film se bloque. Depuis le lecteur 1.6, une vidéo dont l'image ne bouge plus pendant 8 s est sautée (et relue ensuite en direct depuis le site), et une vidéo sans `duration` est coupée 8 s après la fin prévue du film (avant : jusqu'à 15 min d'image figée).
- Programmation : `enabled` (false = désactivé), `from` / `to` (dates AAAA-MM-JJ, incluses), `days` (0 = dimanche … 6 = samedi), `start` / `end` (HH:MM).
- `video` / `image` : `src` (chemin relatif, ex. `media/ski.mp4`), `fit` = `cover` (défaut, plein écran) ou `contain`.
- `promo` : `eyebrow`, `title`, `text`, `price`, `oldPrice`, `badge` (ex. « -40% »), `badgeText`, `image` (photo détourée de préférence), `conditions`.
- `message` : `eyebrow`, `title`, `text`, `footer`.
- `ambiance` : `title`, `text` (fond animé, sans vidéo).
- `list` (agenda, tarifs) : `eyebrow`, `title`, `when` (texte à droite), `note` (bas de page), `rows` = liste de `{tag, label, detail, value, hl, from, to}` (`tag` = pastille à gauche, ex. la date ; `value` = à droite, ex. le prix). Une ligne dont `to` est passé disparaît seule ; la slide disparaît quand il ne reste aucune ligne.
- Couleurs propres à l'élément : `bg`, `ink`, `accent`, `accentInk`, `accent2`.
- `\n` dans un texte = retour à la ligne. Tout est affiché comme du texte, jamais comme du HTML.

## Règles pour les promotions
- Toujours indiquer les dates de l'offre et ses conditions (« dans la limite des stocks disponibles », « sur une sélection »…).
- Un prix barré (`oldPrice`) ou une réduction annoncée doit être calculé sur le prix de référence : le prix le plus bas pratiqué dans les 30 jours précédant la réduction (art. L112-1-1 du Code de la consommation).
- Une promotion est validée par Damien avant publication. Mettre `from` / `to` pour qu'elle s'arrête toute seule.

## Contrôle
- `?debug=1` : bandeau d'état (version, vidéos en mémoire, erreurs). Activable à distance par `"debug": true` dans `content/config.json` (puis `build.py`) : pratique pour faire photographier l'écran ; « mse lu » = film lu depuis la mémoire, « direct lu » = lu depuis le site.
- `?item=N` : affiche seulement l'élément N (aperçu d'une slide).
- Un élément en erreur (fichier absent, vidéo illisible) est sauté automatiquement.

## Contenu (depuis le 26/11/2026)
L'écran est au-dessus des maillots répliques, dans la boutique du supporter. Il alterne résultats de football et pubs des marques.

- `content/sport.json` : slides de sport, réécrit chaque matin par la tâche planifiée « Écran magasin – résultats foot ».
- `content/pubs.json` : films des marques (Nike, adidas, Puma), fournis pour la diffusion en magasin (Interactiv / Oodrive de la centrale, ou commerciaux des marques). Fichiers dans `media/`.
- `content/magasin.json` : messages du magasin (désactivés pour l'instant).
- `content/config.json` : réglages (`sportPerPub` = nombre de slides sport entre deux pubs).
- `python3 build.py` reconstruit `playlist.json` (alternance sport / pub). Toujours lancer build.py avant de pousser.

Types de slides sport :
- `scores` : `eyebrow` (compétition), `title`, `when`, `matches` = liste de `{home, away, hs, as}` (résultat) ou `{home, away, time}` (à venir), `hl:true` pour un club suivi, `comp` pour la compétition d'un club local, `note`.
- `fixture` : match à l'affiche, `eyebrow`, `home`, `away`, `homeColor`, `awayColor`, `date`, `place`.
- Pas de logos ni d'écussons de clubs (droits des marques) : noms et couleurs seulement.
- Une heure de match n'est affichée que si elle est vérifiée sur le site officiel (LFP, UEFA, FFF, FLF) ; sinon le jour seul.

## Écran du rayon cycle (depuis le 05/12/2026)
Deuxième écran Samsung, au-dessus des pneus du rayon cycle. Adresse à mettre en page d'accueil du Web Browser : **https://damien816.github.io/ecran/velo/**

- `velo/index.html` = copie du lecteur `index.html` faite par `build.py` (polices en `../fonts/`) : ne jamais la modifier à la main.
- `velo/playlist.json` est construit par `build.py` à partir de `content/velo/` :
  - `config.json` : réglages (couleurs, horaires, `infoPerVideo` = nombre de slides d'info entre deux films) ;
  - `rando.json` : agenda des randos VTT (Longwy, Metz, Luxembourg, Arlon), mis à jour chaque semaine ; dates vérifiées chez l'organisateur, sinon « à confirmer » ;
  - `atelier.json` : atelier cycles et tarifs (tarifs transmis par Eugenia ; slide désactivée tant qu'ils ne sont pas reçus) ;
  - `nakamura.json` : marque Nakamura et promotions (validées par Damien, avec `from` / `to`) ;
  - `videos.json` : films Nakamura (fichiers dans `media/`, chemin `"../media/nom.mp4"`).
- Ordre de passage : une slide de chaque fichier à tour de rôle (rando, Nakamura, atelier), un film toutes les `infoPerVideo` slides.
