#!/usr/bin/env python3
"""
scaria_system_matrix_extractor v1.0 (Meta5)
Purpose: Dump Firefox bookmark semantics → System Matrix nodes and edges.
"""
import sqlite3, json, hashlib, os, sys

DB_PATH = os.path.expanduser('~/snap/firefox/common/.mozilla/firefox/*.default*/places.sqlite')
def resolve_db():
    from glob import glob
    try:
        return glob(DB_PATH)[0]
    except IndexError:
        raise SystemExit("No Firefox profile with places.sqlite found.")

def semantic_hash(url, title, tags):
    """Deterministic 128-bit signature for a bookmark entry."""
    raw = '|'.join([url, title, ','.join(sorted(tags))]).encode()
    return hashlib.blake2b(raw, digest_size=16).hexdigest()

def extract_bookmarks(db, limit=1000):
    conn = sqlite3.connect(db)
    query = """
        SELECT b.id, p.url, p.title, GROUP_CONCAT(t.title) as tags
        FROM moz_bookmarks b
        JOIN moz_places p ON b.fk = p.id
        LEFT JOIN moz_bookmarks t ON b.parent = t.id AND t.parent = (SELECT id FROM moz_bookmarks WHERE guid='tags________')
        GROUP BY b.id LIMIT ?
    """
    return conn.execute(query, (limit,)).fetchall()

def to_nodes_edges(tuples):
    nodes, edges = [], []
    for id_, url, title, tags_csv in tuples:
        tags = list(filter(None, set(tags_csv.split(','))) if tags_csv else [])
        node = {
            "id": str(id_),
            "url": url,
            "title": title or "",
            "tags": tags,
            "hash": semantic_hash(url, title or "", tags),
            "weight": 1.0  # raw presence; could later map to access count
        }
        nodes.append(node)
        # Edges: tag → bookmark (undirected hyperedge flattening)
        for tag in tags:
            edges.append({"source": str(id_), "target": tag, "weight": 1.0})
    return {"nodes": nodes, "edges": edges}

if __name__ == "__main__":
    db = resolve_db()
    raw = extract_bookmarks(db)
    payload = to_nodes_edges(raw)
    print(json.dumps(payload, indent=2, ensure_ascii=False))
