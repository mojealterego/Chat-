"""Kompaktowe zapytania projektu dla LLM (odpowiednik RQL z intake PDF).

Agent dostaje selekcje scen/ekranow/wezlow zamiast calego JSON IR,
co oszczedza tokeny. Kod wlasny, czysty stdlib.
"""
import copy

COLLECTIONS = ("scenes", "screens", "nodes", "assets", "choices",
               "variables", "forms", "data_models")


def project_summary(doc):
    project = doc.get("project", {}) if isinstance(doc, dict) else {}
    return {"title": project.get("title"),
            "ir_version": doc.get("ir_version"),
            "counts": {name: len(doc.get(name, []))
                       for name in COLLECTIONS
                       if isinstance(doc.get(name), list)}}


def query_project(doc, collection, type_=None, id_=None, contains=None,
                  fields=None, limit=50):
    """Selekcja pozycji kolekcji z projekcja pol i limitem."""
    if collection not in COLLECTIONS:
        raise ValueError("nieznana kolekcja: %s" % collection)
    items = doc.get(collection, []) if isinstance(doc, dict) else []
    if not isinstance(items, list):
        raise ValueError("kolekcja %s nie jest lista" % collection)
    out = []
    for item in items:
        if not isinstance(item, dict):
            continue
        if type_ is not None and item.get("type") != type_:
            continue
        if id_ is not None and item.get("id") != id_:
            continue
        if contains is not None:
            haystack = " ".join(str(item.get(k, "")) for k in
                                ("id", "title", "name", "text", "label"))
            if contains.lower() not in haystack.lower():
                continue
        if fields:
            out.append({f: copy.deepcopy(item[f]) for f in fields
                        if f in item})
        else:
            out.append(copy.deepcopy(item))
        if len(out) >= limit:
            break
    return {"collection": collection, "total": len(items),
            "returned": len(out), "items": out}


def parse_selector(selector):
    """'scenes[type=dialogue].id,title' -> dict zapytania."""
    head, _, fields_part = selector.partition(".")
    collection, _, cond = head.partition("[")
    query = {"collection": collection.strip()}
    cond = cond.rstrip("]").strip()
    if cond:
        key, _, value = cond.partition("=")
        key = key.strip()
        if key not in ("type", "id", "contains"):
            raise ValueError("nieznany warunek: %s" % key)
        query["type_" if key == "type" else
              "id_" if key == "id" else "contains"] = value.strip()
    if fields_part.strip():
        query["fields"] = [f.strip() for f in fields_part.split(",")
                           if f.strip()]
    return query


def run_selector(doc, selector, limit=50):
    query = parse_selector(selector)
    return query_project(doc, limit=limit, **query)
