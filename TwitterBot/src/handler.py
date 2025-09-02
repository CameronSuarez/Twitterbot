from dataclasses import dataclass
import random
import re

@dataclass
class Mention:
    id: str
    author_id: str
    text: str

_hi = ["hey there! 👋", "hi! 👋", "hello! 😊", "yo! 🙌"]
_ping = ["pong 🏓", "pong!", "pong. 🏓"]
_generic = [
    "thanks for the mention! 🙌",
    "appreciate the tag!",
    "ooh, I see you 👀",
    "got it—thanks for looping me in!",
]

def craft_reply(mention: Mention) -> str | None:
    t = mention.text.lower().strip()

    if "ping" in t:
        return random.choice(_ping)

    if re.search(r"\b(hello|hi|hey)\b", t):
        return random.choice(_hi)

    # skip low-signal stuff (only handle + mention, or just a link)
    if len(t.split()) <= 1:
        return None

    return random.choice(_generic)
