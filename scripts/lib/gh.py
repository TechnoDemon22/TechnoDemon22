"""Read public data from the GitHub REST API (standard library only).

Every value is cached in assets/data.json. If a request fails, the last
good value is kept, so a flaky API never breaks the profile.
"""
import base64
import json
import os
import re
import urllib.error
import urllib.request

API = "https://api.github.com"


def _get(path, token):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-renderer",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def _get_file(name, path, token):
    """Text of a file in the repo, or None if the repo doesn't have it."""
    try:
        data = _get(f"/repos/{name}/contents/{path}", token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return base64.b64decode(data["content"]).decode("utf-8", "replace")


def _package_names(name, token):
    """Package names from the repo's requirements.txt and package.json, as written."""
    names = []
    for line in (_get_file(name, "requirements.txt", token) or "").splitlines():
        line = line.split("#")[0].strip()
        if line and not line.startswith("-"):
            names.append(re.split(r"[\s\[<>=!~;@]", line, maxsplit=1)[0].lower())
    pkg = _get_file(name, "package.json", token)
    if pkg:
        try:
            data = json.loads(pkg)
            names += [n.lower() for key in ("dependencies", "devDependencies") for n in data.get(key) or {}]
        except ValueError:
            pass
    return names


def collect(cfg, cache_path, token=None, offline=False):
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            cache = json.load(f)
    repos = dict(cache.get("repos", {}))
    lang_bytes = dict(cache.get("lang_bytes", {}))
    packages = dict(cache.get("packages", {}))
    errors = []

    if not offline:
        user = cfg["profile"]["user"]
        wanted = {f["repo"] for f in cfg.get("featured", [])}
        try:
            owned = _get(f"/users/{user}/repos?per_page=100&type=owner", token)
            # skip forks, private repos and this profile repo (its renderer isn't "your code")
            mine = [r for r in owned
                    if not r["fork"] and not r["private"] and r["name"].lower() != user.lower()]
            public_owned = [r["full_name"] for r in mine]
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            errors.append(f"repo list: {e}")
            mine, public_owned = [], cache.get("public_owned", [])

        # what an automatic card needs: description, topics, dates and packages
        for r in mine:
            name = r["full_name"]
            repos[name] = {**repos.get(name, {}), "description": r["description"] or "",
                           "topics": r.get("topics") or [], "created": r["created_at"],
                           "pushed": r["pushed_at"], "archived": r["archived"],
                           "stars": r["stargazers_count"], "private": r["private"]}
            if packages.get(name, {}).get("pushed") == r["pushed_at"]:
                continue  # nothing pushed since the last look
            try:
                packages[name] = {"pushed": r["pushed_at"], "names": _package_names(name, token)}
            except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
                errors.append(f"{name} packages: {e}")
        measured = sorted(set(public_owned) | set(cfg.get("languages", {}).get("extra_repos", [])))

        for name in sorted(wanted | set(measured)):
            try:
                r = _get(f"/repos/{name}", token)
                repos[name] = {**repos.get(name, {}), "stars": r["stargazers_count"], "private": r["private"]}
            except (urllib.error.URLError, TimeoutError, ValueError) as e:
                errors.append(f"{name}: {e}")
        for name in measured:
            try:
                lang_bytes[name] = _get(f"/repos/{name}/languages", token)
            except (urllib.error.URLError, TimeoutError, ValueError) as e:
                errors.append(f"{name} languages: {e}")
        cache["public_owned"] = public_owned
        cache["measured"] = measured

    cache["repos"], cache["lang_bytes"], cache["packages"] = repos, lang_bytes, packages
    save(cache, cache_path)
    return cache, errors


def save(cache, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
        f.write("\n")


def language_shares(cache, cfg):
    lc = cfg.get("languages", {})
    ignore = set(lc.get("ignore", []))
    measured = cache.get("measured") or list(cache.get("lang_bytes", {}))
    total = {}
    for name in measured:
        for lang, n in cache.get("lang_bytes", {}).get(name, {}).items():
            if lang not in ignore:
                total[lang] = total.get(lang, 0) + n
    s = sum(total.values()) or 1
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[: lc.get("show", 6)]
    # whole percents, with anything under half a percent kept as 0 (shown as "<1%")
    top = [[k, round(100 * v / s)] for k, v in ranked]
    while top and sum(p for _, p in top) > 100:  # rounding can overshoot
        max(top, key=lambda t: t[1])[1] -= 1
    return {"top": [tuple(t) for t in top], "repos": len(measured)}
