"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

_TRACKING_PREFIXES = ("utm_",)
_TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Return a consistently capitalized city name, applying known aliases."""
    if not isinstance(city, str):
        return city
    cleaned = " ".join(city.strip().split())
    if not cleaned:
        return cleaned
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    return min((float(n) for n in nums), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _normalized_text(value):
    return " ".join(str(value or "").casefold().split())


def _canonical_url(url):
    """Remove common analytics parameters so tracking links compare equally."""
    if not url:
        return ""
    try:
        parts = urlsplit(str(url).strip())
        query = [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if not key.casefold().startswith(_TRACKING_PREFIXES)
            and key.casefold() not in _TRACKING_KEYS
        ]
        return urlunsplit((
            parts.scheme.casefold(),
            parts.netloc.casefold(),
            parts.path.rstrip("/") or "/",
            urlencode(query, doseq=True),
            "",  # fragments do not identify a different job
        ))
    except ValueError:
        return str(url).strip().casefold()


def dedupe(jobs):
    """Remove duplicate posts using normalized details and canonical URLs."""
    seen_details, seen_urls, out = set(), set(), []
    for job in jobs:
        details = (
            _normalized_text(job.get("company")),
            _normalized_text(job.get("title")),
            _normalized_text(normalize_city(job.get("city", ""))),
        )
        url = _canonical_url(job.get("url"))
        if details in seen_details or (url and url in seen_urls):
            continue
        seen_details.add(details)
        if url:
            seen_urls.add(url)
        out.append(job)
    return out


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role text, optionally limiting to freshers.

    Results are sorted by posted_on newest first. The input list is not mutated.
    """
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
    ]

    if city:
        wanted_city = normalize_city(city).casefold()
        results = [
            job for job in results
            if normalize_city(job.get("city", "")).casefold() == wanted_city
        ]

    if role_contains:
        needle = str(role_contains).casefold().strip()
        results = [
            job for job in results
            if needle in str(job.get("title", "")).casefold()
        ]

    return sorted(
        results,
        key=lambda job: str(job.get("posted_on") or ""),
        reverse=True,
    )
