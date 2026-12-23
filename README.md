<p align="center"><img src="docs/img/hero.webp" width="100%" alt="Freddy, le bot qui publie sur X, chaque jour, à votre place"></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-f0b63a?style=for-the-badge&labelColor=063a2c" alt="Python 3.13">
  <img src="https://img.shields.io/badge/serveur-aucun-3aa99c?style=for-the-badge&labelColor=063a2c" alt="Aucun serveur">
  <a href="https://github.com/p3sko/Freddy_v1.0.1/actions/workflows/publication.yml"><img src="https://img.shields.io/github/actions/workflow/status/p3sko/Freddy_v1.0.1/publication.yml?style=for-the-badge&label=publication&labelColor=063a2c" alt="État de la dernière publication"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-d13b29?style=for-the-badge&labelColor=063a2c" alt="Licence MIT"></a>
</p>

<p align="center"><a href="https://github.com/p3sko/Freddy_v1.0.1/fork"><img src="docs/img/creer.svg" width="360" alt="Créer mon Freddy"></a></p>

<p align="center"><a href="#in-english">In English</a> · <a href="#installer-freddy">Installer</a> · <a href="#questions-fréquentes">Questions fréquentes</a> · <a href="https://x.com/FreddyTwix">Voir Freddy sur X</a></p>

## C'est quoi, Freddy ?

**Freddy est un petit bot Python qui publie un message daté sur X, une fois par jour.** Il tourne sur GitHub Actions : votre PC peut rester éteint, et il n'y a aucun serveur à louer.

| | Étape | Ce que Freddy fait pour vous |
|:-:|---|---|
| 🔴 | **Vous écrivez** | Un ou plusieurs messages dans `message.txt`. |
| 🟡 | **Freddy prépare** | Il choisit le message du jour, y met la date et vérifie qu'il tient en 280 caractères. |
| 🟢 | **Freddy publie** | Une fois par jour, tout seul. Si ça échoue, GitHub vous le montre en rouge. |

## La vidéo

https://github.com/user-attachments/assets/bc9b8cd3-4420-43de-b44e-39ee6541cba5

<p align="center"><a href="docs/Freddy-trailer.mp4?raw=true">Télécharger la vidéo</a></p>

## 🔴 Vous écrivez

<p align="center"><img src="docs/img/message.webp" width="100%" alt="Le fichier message.txt, où {date} devient la date du jour"></p>

- **Un seul fichier** : tout le texte est dans `message.txt`.
- **La date toute seule** : `{date}` devient la date du jour en français, par exemple « 23 décembre 2026 ».

<p align="center"><img src="docs/img/rotation.webp" width="100%" alt="Plusieurs messages, un par jour, à tour de rôle"></p>

- **Plusieurs messages** : séparez-les par une ligne `---`. Freddy en prend un par jour, à tour de rôle.

```text
Nous sommes le {date}. Ouvrez les yeux.
---
Déjà le {date} ? Suivez le lapin blanc.
```

## 🟡 Vous essayez

<p align="center"><img src="docs/img/simulation.webp" width="100%" alt="Le mode simulation affiche le message sans rien envoyer sur X"></p>

- **Mode simulation** : sur votre PC, Freddy affiche le message sans rien envoyer. C'est le réglage par défaut.
- **280 caractères** : un message trop long n'est jamais envoyé.

## 🟢 Freddy publie

<p align="center"><img src="docs/img/publie.webp" width="100%" alt="Le message publié sur X"></p>

- **Tous les jours** : l'heure et le fuseau horaire se règlent dans le fichier du workflow.
- **Toujours actif** : GitHub coupe les tâches programmées d'un dépôt endormi depuis 60 jours. Freddy fait un petit commit avant, pour continuer.
- **Vos chiffres** : après chaque publication, le nombre d'abonnés et de posts est noté dans le journal du run.

<p align="center"><img src="docs/img/echec.webp" width="100%" alt="Un échec de publication fait passer le run au rouge"></p>

- **Un échec se voit** : le run passe au rouge, avec la raison donnée par X.

## Installer Freddy

Il vous faut un compte GitHub, un compte X et un accès à la [console développeur de X](https://console.x.com/). Selon votre offre, publier par l'API de X peut consommer des crédits payants.

**1. Copiez le dépôt.** Cliquez [**Créer mon Freddy**](https://github.com/p3sko/Freddy_v1.0.1/fork).

**2. Créez vos clés X.** Dans la console de X, créez une application, activez **OAuth 1.0a** avec les droits **lecture et écriture**, puis générez les quatre clés. Générez les jetons d'accès *après* avoir réglé les droits.

**3. Donnez-les à GitHub.** Dans votre copie : **Settings → Secrets and variables → Actions → New repository secret**. Créez ces quatre secrets :

| Nom du secret | Ce que X appelle |
|---|---|
| `X_API_KEY` | API Key (ou Consumer Key) |
| `X_API_SECRET` | API Key Secret (ou Consumer Secret) |
| `X_ACCESS_TOKEN` | Access Token |
| `X_ACCESS_TOKEN_SECRET` | Access Token Secret |

**4. Écrivez votre message** dans `message.txt`.

**5. Allumez Freddy.** Onglet **Actions** → activez les workflows, puis **Publication quotidienne sur X** → **Enable workflow**.

> [!WARNING]
> Le bouton **Run workflow** publie pour de vrai, tout de suite. Pour essayer sans publier, utilisez le mode simulation ci-dessous.

<details><summary><b>Essayer sur votre PC, sans rien publier</b></summary><br>

```powershell
git clone https://github.com/VOTRE-COMPTE/Freddy_v1.0.1.git
cd Freddy_v1.0.1
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python bot_x.py
```

Sur macOS ou Linux, activez l'environnement avec `source .venv/bin/activate`.

Le terminal affiche `[SIMULATION]` suivi de votre message. Rien ne part sur X, et aucune clé n'est nécessaire.

Pour publier depuis votre PC, créez un fichier `.env` avec vos quatre clés et `MODE_SIMULATION=false` :

```dotenv
X_API_KEY=...
X_API_SECRET=...
X_ACCESS_TOKEN=...
X_ACCESS_TOKEN_SECRET=...
MODE_SIMULATION=false
```

`.env` est ignoré par Git. Ne le partagez jamais.
</details>

<details><summary><b>Changer l'heure</b></summary><br>

Dans `.github/workflows/publication.yml` :

```yaml
schedule:
  - cron: "20 4 * * *"            # minute 20, heure 4, tous les jours
    timezone: "Europe/Brussels"
```

Enregistrez la modification sur GitHub : elle s'applique au jour suivant.
</details>

## Questions fréquentes

<details><summary><b>Pourquoi Freddy publie-t-il plus tard que prévu ?</b></summary><br>

L'heure du workflow est une heure de départ souhaitée. GitHub lance les tâches programmées quand il a de la place, souvent avec plusieurs heures de retard. Freddy publie bien chaque jour, mais ne comptez pas sur lui pour une heure précise.
</details>

<details><summary><b>Mes clés sont-elles en sécurité ?</b></summary><br>

Elles restent dans les secrets de votre dépôt GitHub, que personne ne peut relire. Ne les écrivez jamais dans le code, dans le workflow ou dans un message. Si une clé fuit, régénérez-la tout de suite dans la console de X.
</details>

<details><summary><b>Erreur <code>401 Unauthorized</code></b></summary><br>

Une clé manque, est fausse, a été révoquée ou vient d'une autre application. Vérifiez les quatre secrets.
</details>

<details><summary><b>Erreur <code>403 Forbidden</code></b></summary><br>

L'application X doit avoir les droits **lecture et écriture**. Si vous les avez changés après coup, régénérez l'Access Token et son secret. X refuse aussi un message identique à un message récent : gardez `{date}` dans le texte, il change chaque jour.
</details>

<details><summary><b><code>Message trop long</code></b></summary><br>

Le message dépasse 280 caractères une fois la date ajoutée. Raccourcissez-le dans `message.txt`.
</details>

<details><summary><b>Est-ce autorisé par X ?</b></summary><br>

Les comptes automatisés sont soumis aux règles d'automatisation de X. Lisez-les, et évitez les messages répétitifs ou non sollicités.
</details>

<p align="center"><img src="docs/img/lapin.webp" width="100%" alt="Suivez le lapin blanc. Vous saurez pourquoi après…"></p>

## In English

**Freddy is a small Python bot that posts a dated message on X once a day.** It runs on GitHub Actions, so there is no server to rent and your computer can stay off.

1. [Fork this repository](https://github.com/p3sko/Freddy_v1.0.1/fork).
2. In the [X Developer Console](https://console.x.com/), create an app with OAuth 1.0a **read and write** access and generate its four keys. Posting through the X API may use paid credits.
3. In your fork, add them under **Settings → Secrets and variables → Actions**: `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`.
4. Write your text in `message.txt`. `{date}` becomes today's date, written in French. Separate several messages with a `---` line to rotate them, one a day.
5. Enable the workflow in the **Actions** tab. **Run workflow** posts for real; to try without posting, run `python bot_x.py` on your computer, where simulation mode is the default.

GitHub often starts scheduled jobs several hours late: Freddy posts every day, not at an exact time.

---

<details><summary><b>Pour les développeurs</b></summary><br>

```text
bot_x.py                            le bot : message du jour, vérification, publication, chiffres
message.txt                         vos messages
.github/workflows/publication.yml   la publication quotidienne et le maintien en activité
video/                              la réclame, dessinée en HTML et rendue image par image
```

La date en français vient de la liste `mois` de `bot_x.py`.

La réclame : `assets.py` découpe les images, `render.mjs` dessine, `mix.py` monte le son, `render.sh` enchaîne le tout. Les images de cette page en sont tirées (`node render.mjs readme a/readme`, puis `readme.py`). Les images et sons d'origine ne sont pas dans le dépôt.
</details>

**Licence** : MIT, voir [LICENSE](LICENSE). Polices Outfit, Erica One et JetBrains Mono sous licence OFL.

<sub>Freddy est un projet indépendant, sans lien avec X Corp. Aucun lapin n'a été réellement épuisé.</sub>
