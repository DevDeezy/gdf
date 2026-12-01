#!/usr/bin/env python3
"""Refresh Group A standings and fixtures from zerozero.

The page reads JSON inlined in index.html, so both the data files and those
script blocks are rewritten. The plantel in groupA.json is left as it is.
Exit 1, without writing, when zerozero is blocked or the page shape changed.
A push of this file also starts one run so the fetch result is recorded.
"""

import gzip
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUP_PATH = ROOT / "data" / "groupA.json"
MATCHES_PATH = ROOT / "data" / "matches.json"
HTML_PATH = ROOT / "index.html"

GRUPO = "38928"
FASE = "251059"
URLS = [
    f"https://www.zerozero.pt/competicao/campeonato-inatel-de-santarem?grupo={GRUPO}&fase={FASE}",
    f"https://www.zerozero.pt/edicao/campeonato-inatel-santarem-1-fase-2026-27/226387?grupo={GRUPO}&fase={FASE}",
    f"https://www.zerozero.pt/edicao/campeonato-inatel-santarem-1-fase-2026-27/226387/jogos?grupo={GRUPO}&fase={FASE}",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Upgrade-Insecure-Requests": "1",
}

# Names as they appear in the baked-in standings, plus the shorter match labels.
CANONICAL = {
    "gd freixianda": "GD Freixianda",
    "freixianda": "GD Freixianda",
    "gdc seica": "GDC Seica",
    "gd seica": "GDC Seica",
    "seica": "GDC Seica",
    "acdr lobos de carvalhal": "ACDR Lobos de Carvalhal",
    "lobos do carvalhal": "ACDR Lobos de Carvalhal",
    "lobos de carvalhal": "ACDR Lobos de Carvalhal",
    "vilarregense fc": "Vilarregense FC",
    "vilarregense": "Vilarregense FC",
    "gdr sabacheira": "GDR Sabacheira",
    "sabacheira": "GDR Sabacheira",
}
LOGOS = {
    "GD Freixianda": "gd-freixianda.png",
    "GDC Seica": "gdc-seica.png",
    "ACDR Lobos de Carvalhal": "acdr-lobos-de-carvalhal.png",
    "Vilarregense FC": "vilarregense-fc.png",
    "GDR Sabacheira": "gdr-sabacheira.png",
}
EXPECTED = set(LOGOS)
MONTHS = {
    "jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
    "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


class PageError(RuntimeError):
    pass


def fold(value):
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("ç", "c")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def canonical_team(value):
    return CANONICAL.get(fold(value))


def is_blocked(status, body, headers):
    sample = body[:8000].lower()
    header_blob = " ".join(f"{k}:{v}" for k, v in headers.items()).lower()
    markers = (
        "just a moment",
        "attention required",
        "you have been blocked",
        "cf-mitigated",
        "challenge-platform",
        "cf-browser-verification",
        "performing security verification",
        "serviço temporariamente suspenso",
        "servico temporariamente suspenso",
    )
    if any(marker in sample for marker in markers):
        return True
    if status in (403, 429, 503) and "cloudflare" in (sample + header_blob):
        return True
    if "cf-ray" in header_blob and status != 200:
        return True
    return False


def fetch(url):
    delays = (0, 3, 8, 16)
    last = None
    for attempt, delay in enumerate(delays, start=1):
        if delay:
            print(f"retry {attempt} for {url} after {delay}s")
            time.sleep(delay)
        request = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                status = response.status
                raw = response.read()
                headers = {k.lower(): v for k, v in response.headers.items()}
        except urllib.error.HTTPError as error:
            raw = error.read() or b""
            status = error.code
            headers = {k.lower(): v for k, v in error.headers.items()}
        except urllib.error.URLError as error:
            last = (0, "", {"error": str(error.reason)})
            print(f"ZEROZERO_FETCH_STATUS=0 url={url} error={error.reason}")
            continue
        if headers.get("content-encoding", "").lower() == "gzip" or raw[:2] == b"\x1f\x8b":
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        body = raw.decode("utf-8", "replace")
        print(f"ZEROZERO_FETCH_STATUS={status} url={url} bytes={len(body)}")
        last = (status, body, headers)
        if status == 200 and not is_blocked(status, body, headers):
            return status, body, headers
        if is_blocked(status, body, headers):
            title = re.search(r"<title>(.*?)</title>", body, re.I | re.S)
            print(
                "ZEROZERO_FETCH_RESULT=blocked "
                f"status={status} title={title.group(1).strip() if title else 'n/a'}"
            )
            continue
        if status in (429, 500, 502, 503, 504):
            continue
        break
    if last is None:
        raise PageError("zerozero request failed before a response")
    status, body, headers = last
    if is_blocked(status, body, headers) or status != 200:
        title = re.search(r"<title>(.*?)</title>", body or "", re.I | re.S)
        raise PageError(
            "GitHub runner cannot reach zerozero. "
            f"Last status {status}. "
            f"Title: {title.group(1).strip() if title else 'n/a'}. "
            "Fallback is a box-side scrape plus redeploy. "
            "No data files were changed."
        )
    return status, body, headers


class TableGrabber(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.images = []
        self._skip = 0
        self._table = None
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        ad = {k.lower(): v or "" for k, v in attrs}
        if tag in ("script", "style"):
            self._skip += 1
            return
        if self._skip:
            return
        if tag == "img":
            self.images.append((ad.get("alt", ""), ad.get("src", ""), ad.get("title", "")))
        if tag == "table":
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
            return
        if self._skip:
            return
        if tag in ("td", "th") and self._cell is not None:
            text = re.sub(r"\s+", " ", "".join(self._cell)).strip()
            self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if any(self._row):
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            if self._table:
                self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._skip or self._cell is None:
            return
        self._cell.append(data)


def header_map(row):
    labels = {
        "pos": ("#", "pos", "posicao", "posição"),
        "team": ("equipa", "equipe", "clube", "team"),
        "p": ("j", "jogos", "p", "pj"),
        "w": ("v", "vitorias", "vitórias", "w"),
        "d": ("e", "empates", "d"),
        "l": ("derrotas", "l"),
        "gf": ("gm", "golos marcados", "gols marcados", "gf"),
        "ga": ("gs", "gc", "golos sofridos", "gols sofridos", "ga"),
        "gd": ("dg", "sg", "diferenca", "diferença", "gd"),
        "pts": ("pts", "pontos", "p"),
    }
    # "p" is both jogos and pontos. Prefer the later column for points when both exist.
    found = {}
    folded = [fold(cell) for cell in row]
    for index, name in enumerate(folded):
        if name in labels["team"] or "equipa" in name or "equipe" in name:
            found["team"] = index
        elif name in ("j", "jogos", "pj"):
            found["p"] = index
        elif name in ("v", "vitorias", "w"):
            found["w"] = index
        elif name in ("e", "empates"):
            found["d"] = index
        elif name in ("derrotas",):
            found["l"] = index
        elif name in ("gm", "golos marcados", "gols marcados", "gf"):
            found["gf"] = index
        elif name in ("gs", "gc", "golos sofridos", "gols sofridos", "ga"):
            found["ga"] = index
        elif name in ("dg", "sg", "gd") or "diferen" in name:
            found["gd"] = index
        elif name in ("pts", "pontos"):
            found["pts"] = index
        elif name in ("#", "pos", "posicao"):
            found["pos"] = index
    # A bare trailing "p" is points when jogos was already seen as "j".
    if "pts" not in found:
        for index, name in enumerate(folded):
            if name == "p" and found.get("p") != index:
                found["pts"] = index
    if "team" in found and "pts" in found and ("p" in found or "gf" in found):
        return found
    return None


def parse_standings(tables):
    best = None
    for table in tables:
        for header_index, row in enumerate(table):
            columns = header_map(row)
            if not columns:
                continue
            teams = []
            for raw in table[header_index + 1:]:
                if columns["team"] >= len(raw):
                    continue
                name = canonical_team(raw[columns["team"]])
                if not name:
                    continue
                def num(key, default=None):
                    if key not in columns or columns[key] >= len(raw):
                        return default
                    match = re.search(r"-?\d+", raw[columns[key]].replace("−", "-"))
                    return int(match.group(0)) if match else default
                pos = num("pos")
                if pos is None:
                    pos = len(teams) + 1
                teams.append({
                    "pos": pos,
                    "team": name,
                    "logo": LOGOS[name],
                    "P": num("p", 0),
                    "W": num("w"),
                    "D": num("d"),
                    "L": num("l"),
                    "GF": num("gf", 0),
                    "GA": num("ga", 0),
                    "GD": num("gd"),
                    "Pts": num("pts", 0),
                })
            found = {item["team"] for item in teams}
            if EXPECTED.issubset(found):
                # Keep the first occurrence of each expected team, in position order.
                chosen = []
                seen = set()
                for item in teams:
                    if item["team"] in seen or item["team"] not in EXPECTED:
                        continue
                    seen.add(item["team"])
                    chosen.append(item)
                chosen.sort(key=lambda item: item["pos"])
                score = sum(1 for item in chosen if item["W"] is not None)
                if best is None or score > best[0]:
                    best = (score, chosen)
    if best is None:
        raise PageError(
            "zerozero page shape changed: no standings table contained the five Group A teams"
        )
    return best[1]


def visible_text(html):
    html = re.sub(r"(?is)<script[\s\S]*?</script>", " ", html)
    html = re.sub(r"(?is)<style[\s\S]*?</style>", " ", html)
    html = re.sub(r"(?i)<br\s*/?>", "\n", html)
    html = re.sub(r"(?i)</(tr|div|p|li|h\d|td|th)>", "\n", html)
    html = re.sub(r"<[^>]+>", " ", html)
    html = re.sub(r"[ \t]+", " ", html)
    return html


def parse_date(token, year_hint=None):
    token = token.strip()
    iso = re.fullmatch(r"(20\d{2})-(\d{2})-(\d{2})", token)
    if iso:
        return f"{iso.group(1)}-{iso.group(2)}-{iso.group(3)}"
    numeric = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?", token)
    if numeric:
        day, month, year = int(numeric.group(1)), int(numeric.group(2)), numeric.group(3)
        if year is None:
            year = year_hint or (2026 if month >= 8 else 2027)
        return f"{int(year):04d}-{month:02d}-{day:02d}"
    named = re.fullmatch(r"(\d{1,2})\s+([A-Za-zçÇ]+)\.?(?:\s+(20\d{2}))?", token)
    if named:
        month = MONTHS.get(fold(named.group(2))[:3])
        if not month:
            return None
        year = named.group(3) or (2026 if month >= 8 else 2027)
        return f"{int(year):04d}-{month:02d}-{int(named.group(1)):02d}"
    return None


def parse_matches(text):
    played = []
    upcoming = []
    # Date, optional group letter, home, score or time, away.
    pattern = re.compile(
        r"(?P<date>\d{1,2}/\d{1,2}(?:/\d{4})?|\d{1,2}\s+[A-Za-zçÇ]{3,}\.?(?:\s+20\d{2})?)"
        r"(?:\s+[A-H])?\s+"
        r"(?P<home>[A-ZÁÉÍÓÚÂÊÔÃÕÇ][^|\n]{1,60}?)\s+"
        r"(?P<mid>\d{1,2}\s*[-–]\s*\d{1,2}|\d{1,2}:\d{2}|vs\.?|-|–)\s+"
        r"(?P<away>[A-ZÁÉÍÓÚÂÊÔÃÕÇ][^|\n]{1,60}?)(?=\s+(?:\d{1,2}/\d{1,2}|\d{1,2}\s+[A-Za-zçÇ]{3,}|$|\n))",
        re.M,
    )
    current_date = None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        date_only = parse_date(line.split()[0]) if line else None
        if date_only and len(line) < 12:
            current_date = date_only
        for match in pattern.finditer(line):
            home = canonical_team(match.group("home"))
            away = canonical_team(match.group("away"))
            if not home or not away or home == away:
                continue
            if home not in EXPECTED or away not in EXPECTED:
                continue
            when = parse_date(match.group("date")) or current_date
            if not when:
                continue
            mid = match.group("mid").replace("–", "-").replace(" ", "")
            if re.fullmatch(r"\d{1,2}-\d{1,2}", mid):
                played.append({
                    "date": when,
                    "home": home,
                    "score": mid,
                    "away": away,
                    "home_logo": LOGOS[home],
                    "away_logo": LOGOS[away],
                })
            elif re.fullmatch(r"\d{1,2}:\d{2}", match.group("mid")):
                upcoming.append({
                    "date": when,
                    "time": match.group("mid"),
                    "home": home,
                    "away": away,
                    "home_logo": LOGOS[home],
                    "away_logo": LOGOS[away],
                })
    # Deduplicate while keeping order.
    def unique(items, keys):
        seen = set()
        out = []
        for item in items:
            key = tuple(item[name] for name in keys)
            if key in seen:
                continue
            seen.add(key)
            out.append(item)
        return out
    played = unique(played, ("date", "home", "away", "score"))
    upcoming = unique(upcoming, ("date", "time", "home", "away"))
    if not played and not upcoming:
        raise PageError(
            "zerozero page shape changed: no Group A results or fixtures were found"
        )
    played.sort(key=lambda item: (item["date"], item["home"]))
    upcoming.sort(key=lambda item: (item["date"], item["time"], item["home"]))
    return played, upcoming


def fill_record(rows, played):
    """Fill missing W/D/L from played matches and check the table."""
    totals = {name: {"P": 0, "W": 0, "D": 0, "L": 0, "GF": 0, "GA": 0} for name in EXPECTED}
    for match in played:
        home_goals, away_goals = (int(part) for part in match["score"].split("-"))
        for name, goals_for, goals_against in (
            (match["home"], home_goals, away_goals),
            (match["away"], away_goals, home_goals),
        ):
            bucket = totals[name]
            bucket["P"] += 1
            bucket["GF"] += goals_for
            bucket["GA"] += goals_against
            if goals_for > goals_against:
                bucket["W"] += 1
            elif goals_for == goals_against:
                bucket["D"] += 1
            else:
                bucket["L"] += 1
    for row in rows:
        derived = totals[row["team"]]
        if row["W"] is None or row["D"] is None or row["L"] is None:
            if derived["P"] != row["P"] or derived["GF"] != row["GF"] or derived["GA"] != row["GA"]:
                raise PageError(
                    "zerozero standings table has no win/draw/loss columns, and the "
                    f"parsed matches do not add up for {row['team']} "
                    f"(table J/GM/GS {row['P']}/{row['GF']}/{row['GA']}, "
                    f"matches {derived['P']}/{derived['GF']}/{derived['GA']})"
                )
            row["W"] = derived["W"]
            row["D"] = derived["D"]
            row["L"] = derived["L"]
        if row["GD"] is None:
            row["GD"] = row["GF"] - row["GA"]
        points = 3 * row["W"] + row["D"]
        if points != row["Pts"] or row["W"] + row["D"] + row["L"] != row["P"]:
            raise PageError(
                f"standings arithmetic failed for {row['team']}: "
                f"P={row['P']} W={row['W']} D={row['D']} L={row['L']} Pts={row['Pts']}"
            )
    return rows


def crest_notes(images):
    notes = []
    for alt, src, title in images:
        team = canonical_team(alt) or canonical_team(title)
        if not team:
            continue
        filename = src.rsplit("/", 1)[-1].split("?", 1)[0]
        if filename:
            notes.append(f"{team} -> {filename} (local {LOGOS[team]})")
    return notes


def replace_script(html, script_id, payload):
    body = json.dumps(payload, ensure_ascii=False, indent=2)
    if "</script>" in body.lower():
        raise PageError(f"refusing to inline {script_id}: payload contains a script closer")
    pattern = re.compile(
        rf'(<script type="application/json" id="{re.escape(script_id)}">\s*)'
        rf'[\s\S]*?(\s*</script>)'
    )
    updated, count = pattern.subn(rf"\1{body}\2", html, count=1)
    if count != 1:
        raise PageError(f"index.html is missing the {script_id} script block")
    return updated


def write_outputs(standings, played, upcoming):
    current = json.loads(GROUP_PATH.read_text(encoding="utf-8"))
    if "players" not in current:
        raise PageError("data/groupA.json has no players array to preserve")
    group = {"standings": standings, "players": current["players"]}
    matches = {"played": played, "upcoming": upcoming}
    GROUP_PATH.write_text(json.dumps(group, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    MATCHES_PATH.write_text(json.dumps(matches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    html = HTML_PATH.read_text(encoding="utf-8")
    html = replace_script(html, "group-data", group)
    html = replace_script(html, "matches-data", matches)
    HTML_PATH.write_text(html, encoding="utf-8")


def main():
    pages = []
    blocked = None
    for url in URLS:
        try:
            status, body, headers = fetch(url)
        except PageError as error:
            blocked = error
            continue
        pages.append(body)
        print(f"ZEROZERO_FETCH_RESULT=200 url={url}")
        break
    if not pages:
        print("ZEROZERO_FETCH_RESULT=blocked")
        raise SystemExit(str(blocked or "zerozero was not fetched"))
    html = "\n".join(pages)
    # Pull a jogos page too when the first URL was only the summary.
    if "jogos" not in URLS[0] and pages:
        try:
            _, extra, _ = fetch(URLS[-1])
            html += "\n" + extra
        except PageError as error:
            print(f"jogos page skipped: {error}")
    grabber = TableGrabber()
    grabber.feed(html)
    standings = parse_standings(grabber.tables)
    played, upcoming = parse_matches(visible_text(html))
    standings = fill_record(standings, played)
    for note in crest_notes(grabber.images):
        print("crest", note)
    write_outputs(standings, played, upcoming)
    print(
        f"updated standings={len(standings)} played={len(played)} upcoming={len(upcoming)}"
    )


if __name__ == "__main__":
    try:
        main()
    except PageError as error:
        print(f"ZEROZERO_FETCH_RESULT=failed {error}", file=sys.stderr)
        sys.exit(1)
