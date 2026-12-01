# FlashMaths : contenu officiel

Ce dépôt est **la seule source de contenu** de l'app iOS FlashMaths : niveaux, chapitres et
questions QCM. L'app ne contient aucune question intégrée. Elle télécharge ce dépôt **à chaque
lancement**, puis le garde en cache pour fonctionner hors ligne.

| | |
|---|---|
| Éditeur web (le plus simple) | **https://alexsmz.github.io/FlashMaths_pub/** (ou ouvre `index.html`) |
| Source lue par l'app | `https://raw.githubusercontent.com/alexsmz/FlashMaths_pub/main/` |
| Vérification automatique | GitHub Actions lance `validate.py` à chaque push |
| Dans l'app | Statistiques → **Contenu GitHub** → « Synchroniser maintenant » |

> ⏱️ GitHub met en cache les fichiers « raw » environ **5 minutes** : après une publication,
> attends un peu puis relance l'app ou touche « Synchroniser maintenant ».

## Modifier le contenu avec l'éditeur web

1. Ouvre l'éditeur : il charge tout le programme depuis ce dépôt.
2. Choisis un chapitre à gauche (ou **＋ Chapitre**), puis **＋ Nouvelle question**.
3. Écris l'énoncé, les 4 réponses, touche la lettre de la bonne réponse et ajoute l'explication.
   La barre d'outils insère les formules (fraction, racine, intégrale, limite, vecteur, ℝ, π, ≤, ≥, ≠, ×, ∈, `$…$`)
   et l'aperçu montre la carte comme sur l'iPhone (grille 2×2 + correction).
4. **Publier sur GitHub** : un seul commit sur `main` (le numéro de version augmente tout seul).

Pour publier en 1 clic, l'éditeur demande un jeton GitHub « fine-grained » (⚙︎) :
1. https://github.com/settings/personal-access-tokens/new
2. Repository access : *Only select repositories* → `alexsmz/FlashMaths_pub` ; Permissions → *Contents : Read and write*.
3. Colle le jeton `github_pat_…` dans l'éditeur. Il reste **uniquement dans ton navigateur** (localStorage), jamais dans le dépôt.

Sans jeton : **Exporter ▾ → Télécharger JSON / Copier le JSON**, puis remplace les fichiers et pousse avec git.

## Format des fichiers

```
manifest.json            ← structure complète : niveaux + chapitres (dans l'ordre de l'app)
chapters/<id>.json       ← les questions d'un chapitre
index.html               ← éditeur web
validate.py              ← vérification (aussi lancée par GitHub Actions)
```

### `manifest.json` (schéma 2)

```json
{
  "schemaVersion": 2,
  "contentVersion": 1,
  "updatedAt": "2026-12-01",
  "levels": [
    { "id": "Tle", "name": "Terminale", "shortName": "Tle", "cycle": "Lycée", "color": "green" }
  ],
  "chapters": [
    { "id": "T-integration", "level": "Tle", "title": "Intégration", "subtitle": "Primitives et intégrales",
      "symbol": "sum", "file": "chapters/T-integration.json" }
  ]
}
```

- **Ordre** : l'app affiche les niveaux et les chapitres dans l'ordre de ces listes.
- **Ajouter / retirer / renommer** un niveau ou un chapitre ici le fait apparaître, disparaître ou changer dans l'app au lancement suivant.
- `color` : `red`, `orange`, `yellow`, `green`, `mint`, `teal`, `cyan`, `blue`, `indigo`, `purple`, `pink`, `brown`, `gray` ou `#RRGGBB`.
- `symbol` : nom d'un [SF Symbol](https://developer.apple.com/sf-symbols/) (ex. `function`, `sum`, `x.squareroot`, `triangle`).
- Un niveau sans chapitre n'est pas affiché.

### `chapters/<id>.json`

```json
{
  "chapterId": "T-integration",
  "questions": [
    {
      "id": "tint-001",
      "prompt": "Calculer $\\int_0^1 x^2\\,dx$.",
      "choices": ["\\frac{1}{3}", "\\frac{1}{2}", "1", "\\frac{2}{3}"],
      "correctIndex": 0,
      "explanation": "Une primitive de $x^2$ est $\\frac{x^3}{3}$, donc l'intégrale vaut $\\frac{1}{3}$."
    }
  ]
}
```

| Champ | Règle |
|---|---|
| `id` | **Unique dans tout le dépôt**, ne change jamais (il relie tes statistiques et tes erreurs). |
| `prompt` | Énoncé non vide : texte + formules entre `$…$` (ou `$$…$$` pour une formule centrée). |
| `choices` | **Exactement 4** réponses **différentes**, écrites en LaTeX **sans `$`**. |
| `correctIndex` | `0`, `1`, `2` ou `3` (A, B, C, D). L'app remélange les réponses à l'affichage. |
| `explanation` | Obligatoire : affichée après la réponse. |

Un QCM tire 20 questions au hasard (ou toutes si le chapitre en a moins). Une question invalide
est **ignorée** par l'app et listée dans Statistiques → Contenu GitHub.

## Astuces LaTeX

En JSON, **chaque `\` est doublé** (`\\frac{1}{2}`). L'éditeur web le fait pour toi.

| Pour écrire | LaTeX |
|---|---|
| fraction, racine | `\frac{1}{2}`, `\sqrt{2}` |
| puissance, indice | `x^{2}`, `u_{n+1}` |
| intégrale, limite | `\int_0^1 f(x)\,dx`, `\lim_{x \to +\infty}` |
| vecteur, ℝ, π | `\vec{AB}`, `\mathbb{R}`, `\pi` |
| ≤ ≥ ≠ × ∈ ⇔ | `\le`, `\ge`, `\neq`, `\times`, `\in`, `\iff` |
| virgule décimale 2,5 | `2,\!5` (sinon un espace apparaît après la virgule) |
| intervalle | `[0\,;3]` |
| texte dans une formule | `\text{si }` |

## Vérifier et publier avec git

```bash
python3 validate.py
git add -A && git commit -m "Nouvelles fiches" && git push
```

GitHub Actions relance `validate.py` sur chaque push (croix rouge = fichier à corriger),
puis met à jour l'éditeur web (branche `gh-pages`).
