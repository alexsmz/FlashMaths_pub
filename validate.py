#!/usr/bin/env python3
"""Vérifie le contenu FlashMaths avant publication (aucune dépendance externe).

Usage : python3 validate.py        (depuis la racine du dépôt)
Code de sortie 0 = tout est bon, 1 = au moins une erreur (utilisé par GitHub Actions).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SAFE_PATH = re.compile(r"^[A-Za-z0-9_\-./]+$")
SAFE_ID = re.compile(r"^[A-Za-z0-9_\-]+$")
COLORS = {"red", "orange", "yellow", "green", "mint", "teal", "cyan", "blue", "indigo", "purple", "pink", "brown", "gray"}
MIN_QUESTIONS = 4

errors, warnings = [], []
def err(where, msg): errors.append(f"✗ {where} : {msg}")
def warn(where, msg): warnings.append(f"! {where} : {msg}")

def braces_ok(s):
    depth, prev = 0, ""
    for c in s:
        if c == "{" and prev != "\\": depth += 1
        elif c == "}" and prev != "\\":
            depth -= 1
            if depth < 0: return False
        prev = c
    return depth == 0

def check_text(where, label, s):
    if s.count("$") % 2: err(where, f"{label} : nombre de $ impair (formule non fermée)")
    if not braces_ok(s): err(where, f"{label} : accolades {{ }} déséquilibrées")

def load(rel):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError: err(rel, "fichier introuvable")
    except json.JSONDecodeError as e: err(rel, f"JSON invalide ligne {e.lineno} col {e.colno} : {e.msg}")
    return None

def nonempty(v): return isinstance(v, str) and v.strip() != ""

def main():
    m = load("manifest.json")
    if m is None: return report()
    if m.get("schemaVersion") not in (1, 2): err("manifest.json", "schemaVersion doit valoir 2")
    if not isinstance(m.get("contentVersion"), int): err("manifest.json", "contentVersion doit être un entier")

    level_ids = []
    for i, lv in enumerate(m.get("levels") or []):
        w = f"manifest.json levels[{i}]"
        if not isinstance(lv, dict): err(w, "objet attendu"); continue
        if not nonempty(lv.get("id")) or not SAFE_ID.match(lv["id"]): err(w, "id manquant ou invalide (lettres, chiffres, - et _)"); continue
        if lv["id"] in level_ids: err(w, f"niveau « {lv['id']} » en double")
        if not nonempty(lv.get("name")): err(w, "name manquant")
        c = lv.get("color")
        if c is not None and c not in COLORS and not re.match(r"^#[0-9A-Fa-f]{6}$", str(c)): warn(w, f"couleur « {c} » inconnue (nom Apple ou #RRGGBB)")
        level_ids.append(lv["id"])
    if m.get("schemaVersion") == 2 and not level_ids: err("manifest.json", "« levels » doit lister au moins un niveau")

    entries = m.get("chapters")
    if not isinstance(entries, list) or not entries: err("manifest.json", "« chapters » doit être une liste non vide"); return report()
    chapter_ids, seen_q, listed, total, used_levels = set(), {}, set(), 0, set()
    for n, e in enumerate(entries):
        w = f"manifest.json chapters[{n}]"
        if not isinstance(e, dict): err(w, "objet attendu"); continue
        cid, rel = e.get("id"), e.get("file")
        if not nonempty(cid) or not SAFE_ID.match(cid): err(w, "id de chapitre manquant ou invalide"); continue
        if cid in chapter_ids: err(w, f"chapitre « {cid} » en double")
        chapter_ids.add(cid)
        if level_ids and e.get("level") not in level_ids: err(w, f"« {cid} » : level « {e.get('level')} » absent de « levels »")
        used_levels.add(e.get("level"))
        if level_ids and not nonempty(e.get("title")): err(w, f"« {cid} » : title manquant")
        if not nonempty(rel) or not SAFE_PATH.match(rel) or ".." in rel or rel.startswith("/"): err(w, f"« {cid} » : chemin de fichier refusé « {rel} »"); continue
        listed.add(os.path.normpath(rel))
        data = load(rel)
        if data is None: continue
        if data.get("chapterId") != cid: err(rel, f"chapterId « {data.get('chapterId')} » ≠ id du manifest « {cid} »")
        qs = data.get("questions")
        if not isinstance(qs, list) or not qs: err(rel, "« questions » doit être une liste non vide"); continue
        if len(qs) < MIN_QUESTIONS: warn(rel, f"seulement {len(qs)} question(s)")
        for i, q in enumerate(qs):
            qid = q.get("id") if isinstance(q, dict) else None
            where = f"{rel} #{i + 1} ({qid or 'sans id'})"
            if not isinstance(q, dict): err(where, "question invalide"); continue
            if not nonempty(qid): err(where, "id manquant")
            elif qid in seen_q: err(where, f"id déjà utilisé dans {seen_q[qid]}")
            else: seen_q[qid] = rel
            if not nonempty(q.get("prompt")): err(where, "énoncé (prompt) vide")
            else: check_text(where, "énoncé", q["prompt"])
            ch = q.get("choices")
            if not isinstance(ch, list) or len(ch) != 4 or not all(isinstance(c, str) for c in ch):
                err(where, "il faut exactement 4 réponses (chaînes)")
            else:
                t = [c.strip() for c in ch]
                if any(not c for c in t): err(where, "réponse vide")
                if len(set(t)) != 4: err(where, "réponses en double")
                for c in t:
                    if "$" in c: err(where, f"réponse « {c} » : pas de $ dans les réponses (elles sont déjà en LaTeX)")
                    if not braces_ok(c): err(where, f"réponse « {c} » : accolades déséquilibrées")
            k = q.get("correctIndex")
            if not isinstance(k, int) or isinstance(k, bool) or not 0 <= k <= 3: err(where, "correctIndex doit valoir 0, 1, 2 ou 3 (A, B, C, D)")
            if not nonempty(q.get("explanation")): err(where, "explication vide")
            else: check_text(where, "explication", q["explanation"])
            total += 1
    for lid in level_ids:
        if lid not in used_levels: warn(f"niveau {lid}", "aucun chapitre : il ne sera pas affiché")
    d = os.path.join(ROOT, "chapters")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json") and os.path.normpath(f"chapters/{f}") not in listed:
                warn(f"chapters/{f}", "absent de manifest.json : l'app ne le chargera pas")
    return report(total, len(level_ids), len(chapter_ids))

def report(total=0, nl=0, nc=0):
    for w in warnings: print(w)
    for e in errors: print(e)
    if errors:
        print(f"\n{len(errors)} erreur(s). Corrige-les avant de publier.")
        return 1
    print(f"✓ OK : {nl} niveaux, {nc} chapitres, {total} questions valides" + (f" ({len(warnings)} avertissement(s))" if warnings else "") + ".")
    return 0

if __name__ == "__main__":
    sys.exit(main())
