"""Cleaning of single values: text, dates, ratings, language."""
import html
import re
import unicodedata
from datetime import datetime, timedelta, timezone

from langdetect import DetectorFactory, LangDetectException, detect_langs

DetectorFactory.seed = 0   # same answer every time

TAG = re.compile(r"</?[a-zA-Z][^<>]*>")
INVISIBLE = re.compile("[\u200b\u200e\u200f\u2060\ufeff\u00ad\ufffd]")
EMAIL = re.compile(r"[\w.+-]+@[A-Za-z][\w-]*(?:\.[\w-]+)*")
URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
LONG_NUMBER = re.compile(r"(?<![\w.])\+?\(?\d(?:[ ().-]{0,2}\d){8,}(?!\w)")   # phone, order, card numbers
# UTF-8 that was read as Windows-1252, such as "donâ€™t" for "don’t".
BYTES = {bytes([b]).decode("cp1252", "ignore") or chr(b): b for b in range(0x80, 0x100)}
GARBLED = re.compile("[ÂÃâð][" + "".join(re.escape(c) for c, b in BYTES.items() if b < 0xC0) + "]{1,3}")
PLACEHOLDERS = {"no further comments were provided"}   # filled in by the site, not the customer
# Adverts posted as reviews: mostly "we recover your lost crypto", also credit repair and miracle cures.
SPAM = re.compile("|".join([
    r"recovery (?:team|expert|agent|agency|company|firm|specialist|coin|group|hacker)s?\b",
    r"\b(?:recover|reclaim|retriev|got)\w*\b.{0,60}\b(?:bitcoins?|btc|usdt|crypto\w*|ethereum|stolen (?:funds|coins?)|scammed (?:funds|money))\b",
    r"\b(?:bitcoins?|btc|usdt|crypto\w*|ethereum|binary options?|forex|scammed)\b.{0,200}\b(?:recover(?:ed|ing|y)|reclaim\w*|retriev\w*|got (?:it|my money|everything) back)\b",
    r"\b(?:recover|reclaim)\w* (?:my|your|the|all|all my|their) (?:lost|stolen|scammed) ",
    r"\bhacker\w*\b.{0,80}\b(?:hire|recommend|contact|trust\w*|genuine|legit\w*)|\b(?:hire|recommend|contact|trust\w*|genuine|legit\w*)\b.{0,40}\bhacker\w*\b",
    r"investment (?:fraud|scam)|team in my bio|\b(?:trading platform|broker|invested)\b.{0,250}\b(?:withdraw\w*|my funds)\b",
    r"@\s*[*]?\s*g\s*[*]?\s*mail\s*[*]?\s*\.|\bat \w+ dot com\b|cyberdon|asset\s*7|bridge\s*reclaim",
    r"credit repair|credit score.{0,40}\b(?:increased|raised|boosted)|\bspell ?caster|herbal (?:remedy|cure)|\bcured my\b",
    r"\b(?:whats\s*app|telegram)\b.{0,15}(?:\+|\[number\]|@)",
]), re.I | re.S)
ENGLISH = set("the a an and i it is was to of my for in this that with not they so but have very you are on as me be "
              "great love good would no from we these had really had just all will them out when at".split())


def _repair(match) -> str:
    try:
        return bytes(BYTES[c] for c in match[0]).decode("utf-8")
    except UnicodeError:
        return match[0]


def clean_text(value) -> str:
    """Readable text on one line, with contact details masked."""
    text = str(value or "")
    text = html.unescape(html.unescape(text))   # some sites escape twice
    text = TAG.sub(" ", text)
    text = GARBLED.sub(_repair, text).replace("â€", "”")
    text = unicodedata.normalize("NFC", INVISIBLE.sub("", text))
    text = "".join(" " if unicodedata.category(c) == "Cc" else c for c in text)
    text = URL.sub("[url]", EMAIL.sub("[email]", text))
    text = LONG_NUMBER.sub("[number]", text)
    return " ".join(text.split())


def has_words(text) -> bool:
    if text.casefold().strip(" .") in PLACEHOLDERS:
        return False
    return any(c.isalpha() for c in re.sub(r"\[(?:url|email|number)\]", "", text))


def is_spam(text) -> bool:
    plain = unicodedata.normalize("NFKC", text)                  # fancy letters back to normal ones
    joined = re.sub(r"\b(?:\w ){3,}\w\b", lambda m: m[0].replace(" ", ""), plain)   # "H A C K E R" -> "HACKER"
    return bool(SPAM.search(joined))


def clean_rating(value) -> int | None:
    """A whole number from 1 to 5, or None."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return int(number) if number in (1, 2, 3, 4, 5) else None


def clean_date(value) -> str | None:
    """UTC time as 2026-12-21T19:55:04Z, or None if unreadable or in the future.
    A time without a zone is taken as UTC."""
    try:
        moment = datetime.fromisoformat(str(value).strip())
    except ValueError:
        return None
    moment = moment.replace(tzinfo=moment.tzinfo or timezone.utc).astimezone(timezone.utc)
    if not datetime(1995, 1, 1, tzinfo=timezone.utc) < moment < datetime.now(timezone.utc) + timedelta(days=1):
        return None
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def language_of(text, stated=None) -> str:
    """Language code. Short text is too little to judge, so it keeps the
    language the source stated (English if none)."""
    stated = (stated or "en")[:2].lower()
    words = re.findall(r"[^\W\d_]+", text.lower())
    if words and sum(w in ENGLISH for w in words) / len(words) >= 0.2:
        return "en"
    if len(text) < 40:
        return stated
    try:
        best = detect_langs(text)[0]
    except LangDetectException:
        return stated
    return best.lang[:2] if best.prob > 0.95 else stated


def fingerprint(text) -> str:
    """Same for two texts that differ only in case, spacing or punctuation."""
    return "".join(c for c in text.casefold() if c.isalnum())
