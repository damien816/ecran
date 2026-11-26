# Écran du magasin : affichage dynamique

Page web affichée en continu par l'écran Samsung Smart Signage du magasin Intersport Mont-Saint-Martin (source « Web Browser », page d'accueil = l'adresse GitHub Pages de ce dépôt). Le contenu est géré par Claude : on modifie `playlist.json` (et `media/`), puis on pousse. L'écran relit la playlist toutes les `updateEveryMinutes` minutes, sans rechargement de la page.

Ce dépôt est **public** : n'y mettre que du contenu destiné aux clients du magasin (jamais de prix d'achat, de données clients ni de documents internes).

## Fichiers
- `index.html` : le lecteur (autonome, aucune dépendance externe). Compatible avec le navigateur Tizen 6.5 / 7 (Chromium 85+) : pas de `?.` ni de `??`.
- `playlist.json` : ce qui passe à l'écran.
- `media/` : vidéos MP4 (H.264, 1920 x 1080, sans son, 30 Mo maximum par fichier, idéalement 5 à 20 Mo) et images JPG/PNG.
- `fonts/` : Barlow et Barlow Condensed (SIL Open Font License 1.1).

## playlist.json
Champs généraux :
- `version` : à changer à chaque publication (affichée sur la slide de test).
- `player` : version du lecteur attendue. Si elle est plus récente que celle de `index.html` déjà chargé, l'écran recharge la page (au plus une fois par 30 min).
- `updateEveryMinutes` (3 par défaut), `defaultDuration` en secondes (12 par défaut).
- `colors` : couleurs par défaut (`bg`, `ink`, `accent`, `accentInk`, `accent2`).
- `hours` (facultatif) : `{"start":"09:00","end":"19:30"}`, écran noir en dehors des horaires. Préférer la minuterie marche/arrêt de l'écran.
- `videoCacheMB` (300 par défaut) : les vidéos sont gardées en mémoire pour ne pas être retéléchargées à chaque boucle.

Champs de chaque élément de `items` :
- `type` : `video`, `image`, `promo`, `message`, `ambiance`, `test`.
- `duration` (s) ; pour une vidéo, elle passe en entier, `loops` fois (1 par défaut), sauf si `duration` est fixé.
- Programmation : `enabled` (false = désactivé), `from` / `to` (dates AAAA-MM-JJ, incluses), `days` (0 = dimanche … 6 = samedi), `start` / `end` (HH:MM).
- `video` / `image` : `src` (chemin relatif, ex. `media/ski.mp4`), `fit` = `cover` (défaut, plein écran) ou `contain`.
- `promo` : `eyebrow`, `title`, `text`, `price`, `oldPrice`, `badge` (ex. « -40% »), `badgeText`, `image` (photo détourée de préférence), `conditions`.
- `message` : `eyebrow`, `title`, `text`, `footer`.
- `ambiance` : `title`, `text` (fond animé, sans vidéo).
- Couleurs propres à l'élément : `bg`, `ink`, `accent`, `accentInk`, `accent2`.
- `\n` dans un texte = retour à la ligne. Tout est affiché comme du texte, jamais comme du HTML.

## Règles pour les promotions
- Toujours indiquer les dates de l'offre et ses conditions (« dans la limite des stocks disponibles », « sur une sélection »…).
- Un prix barré (`oldPrice`) ou une réduction annoncée doit être calculé sur le prix de référence : le prix le plus bas pratiqué dans les 30 jours précédant la réduction (art. L112-1-1 du Code de la consommation).
- Une promotion est validée par Damien avant publication. Mettre `from` / `to` pour qu'elle s'arrête toute seule.

## Contrôle
- `?debug=1` : bandeau d'état (version, vidéos en mémoire, erreurs).
- `?item=N` : affiche seulement l'élément N (aperçu d'une slide).
- Un élément en erreur (fichier absent, vidéo illisible) est sauté automatiquement.
