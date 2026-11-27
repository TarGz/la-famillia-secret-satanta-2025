#!/usr/bin/env python3
"""Secret Santa La Famillia 2026: draw + one page per person."""
import html, json, secrets, string, unicodedata
from pathlib import Path

PARTICIPANTS = [
    "Annie", "Jacques", "Vincent", "Nathalie", "Aroldo", "Laurence", "Patrick",
    "Mathilde", "Julien", "Aurélie", "Oscar", "Jeanne", "Léon", "Clarence", "Fabienne",
]
BASE_URL = "https://targz.github.io/la-famillia-secret-satanta-2025/"
HERE = Path(__file__).parent
MAPPING = HERE / "secret_santa_mapping_2026.json"


def slug(name):
    nfd = unicodedata.normalize("NFD", name)
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn").lower().replace(" ", "-")


def rand(n=8):
    return "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(n))


def draw(people):
    rng = secrets.SystemRandom()
    while True:
        receivers = people[:]
        rng.shuffle(receivers)
        if all(g != r for g, r in zip(people, receivers)):
            return dict(zip(people, receivers))


def main():
    if MAPPING.exists():
        raise SystemExit(f"{MAPPING.name} existe deja: tirage deja fait, je ne touche a rien.")
    assert len(set(PARTICIPANTS)) == len(PARTICIPANTS), "doublon dans la liste"
    matches = draw(PARTICIPANTS)
    # checks
    assert sorted(matches) == sorted(PARTICIPANTS)
    assert sorted(matches.values()) == sorted(PARTICIPANTS)
    assert all(g != r for g, r in matches.items())

    tpl = (HERE / "template_2026.html").read_text(encoding="utf-8")
    mapping = {}
    for giver, receiver in matches.items():
        fn = f"{slug(giver)}-{rand()}.html"
        page = tpl.replace("__GIVER__", html.escape(giver)).replace("__RECEIVER__", html.escape(receiver))
        (HERE / fn).write_text(page, encoding="utf-8")
        mapping[giver] = {"receiver": receiver, "filename": fn, "url": BASE_URL + fn}
    MAPPING.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")

    msgs = ["# Liens Secret Santa 2026\n"]
    for g in PARTICIPANTS:
        msgs.append(f"**{g}** : {mapping[g]['url']}\n")
    (HERE / "messages_whatsapp_2026.md").write_text("\n".join(msgs), encoding="utf-8")
    print(f"OK: {len(mapping)} pages")


if __name__ == "__main__":
    main()
