import datetime as dt
import json
import re
import sys
from pathlib import Path

import tweepy
from dotenv import load_dotenv
from os import getenv
load_dotenv()

MODE_SIMULATION = getenv("MODE_SIMULATION", "true").lower() == "true"
# Le message se règle dans message.txt (depuis S17) ; {date} devient la date du jour
FICHIER_MESSAGE = Path(__file__).with_name("message.txt")
MESSAGE_PAR_DEFAUT = "Nous vous rappelons qu’en ce {date}, vous pouvez toujours sortir de la Matrice. Ouvrez vos esprits, ouvrez les yeux. Vous pouvez toujours cesser d’être leur produit."


def creer_client_x():
    api_key = getenv("X_API_KEY")
    api_secret = getenv("X_API_SECRET")
    access_token = getenv("X_ACCESS_TOKEN")
    access_token_secret = getenv("X_ACCESS_TOKEN_SECRET")

    return tweepy.Client(
        consumer_key=api_key,
        consumer_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret)

mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

def lire_messages():
    # plusieurs messages séparés par une ligne « --- » : un par jour, à tour de rôle
    texte = FICHIER_MESSAGE.read_text(encoding="utf-8") if FICHIER_MESSAGE.exists() else ""
    messages = [m.strip() for m in re.split(r"^\s*---\s*$", texte, flags=re.M) if m.strip()]
    return messages or [MESSAGE_PAR_DEFAUT]

def creer_message():
    maintenant = dt.datetime.now()
    mois_fr = mois[maintenant.month - 1]
    date_formatee = f"{maintenant.day} {mois_fr} {maintenant.year}"
    messages = lire_messages()
    # même choix que l'aperçu de S17 : numéro du jour modulo le nombre de messages
    modele = messages[maintenant.date().toordinal() % len(messages)]
    return modele.replace("{date}", date_formatee)

def verifier_message(texte):
    limite_x = 280
    return len(texte) <= limite_x

def publier_sur_x(client, texte, simulation):
    if simulation:
        print(f"[SIMULATION] {texte}")
        return None
    try:
        reponse = client.create_tweet(text=texte)
        print("Publication réussie")
        return reponse.data.get("id")
    except tweepy.TweepyException as erreur:
        print(f"Échec de la publication : {erreur}")
        sys.exit(1)  # le run passe au rouge : GitHub et S17 voient l'échec

def noter_chiffres(client, tweet_id):
    # S17 lit cette ligne sur GitHub (aucune clé X sur le PC) ; un chiffre illisible ne fait jamais échouer le run
    try:
        moi = client.get_me(user_fields=["public_metrics"]).data
        m = moi.public_metrics
        print("::notice title=freddy-stats::" + json.dumps({
            "followers": m["followers_count"], "following": m["following_count"], "posts": m["tweet_count"],
            "username": moi.username, "tweet": tweet_id}))
    except Exception as erreur:
        print(f"Chiffres X illisibles : {erreur}")

def main():
    client = creer_client_x()
    message = creer_message()
    if not verifier_message(message):
        print("Message trop long")
        sys.exit(1)
    tweet_id = publier_sur_x(client, message, MODE_SIMULATION)
    if tweet_id:
        noter_chiffres(client, tweet_id)

if __name__ == "__main__":
    main()
