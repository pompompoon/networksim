import csv
import io
import os
import random

import networkx as nx
from flask import Flask, jsonify, request, send_file


app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _decode_upload(file_storage):
    raw = file_storage.read()
    for encoding in ("utf-8-sig", "utf-8", "cp932", "shift_jis"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def _parse_adjacency_matrix(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        raise ValueError("ファイルが空です。")

    first_line = text.split("\n", 1)[0]
    delimiter = "\t" if "\t" in first_line else ","
    rows = [
        [cell.strip() for cell in row]
        for row in csv.reader(io.StringIO(text), delimiter=delimiter)
        if row and any(cell.strip() for cell in row)
    ]

    if len(rows) < 2 or len(rows[0]) < 2:
        raise ValueError("隣接行列の形式を確認してください。")

    node_names = rows[0][1:]
    if not all(node_names):
        raise ValueError("ヘッダー行にノード名が必要です。")

    matrix_rows = rows[1:]
    row_names = [row[0] for row in matrix_rows]
    if len(matrix_rows) != len(node_names):
        raise ValueError("ノード数と行数が一致していません。")

    graph = nx.Graph()
    graph.add_nodes_from(node_names)

    for i, row in enumerate(matrix_rows):
        if not row_names[i]:
            raise ValueError(f"{i + 2}行目のノード名が空です。")

        values = row[1:]
        if len(values) != len(node_names):
            raise ValueError(f"{i + 2}行目の列数が一致していません。")

        for j, value in enumerate(values):
            if i == j:
                continue
            try:
                connected = float(value) != 0
            except ValueError:
                connected = value.lower() in {"true", "yes", "y", "on"}

            if connected:
                graph.add_edge(row_names[i], node_names[j])

    for name in row_names:
        if name not in graph:
            graph.add_node(name)

    if graph.number_of_nodes() == 1:
        positions = {next(iter(graph.nodes)): (0.0, 0.0)}
    else:
        positions = nx.spring_layout(graph, seed=42)

    nodes = [
        {"id": str(node), "x": float(positions[node][0]), "y": float(positions[node][1])}
        for node in graph.nodes
    ]
    edges = [
        {"source": str(source), "target": str(target)}
        for source, target in graph.edges
    ]

    return {"nodes": nodes, "edges": edges, "node_names": [str(n) for n in graph.nodes]}


def _simulate(nodes, edges, start_node, probability, days):
    node_ids = [str(node["id"]) for node in nodes]
    if start_node not in node_ids:
        raise ValueError("開始ノードが見つかりません。")

    graph = nx.Graph()
    graph.add_nodes_from(node_ids)
    for edge in edges:
        graph.add_edge(str(edge["source"]), str(edge["target"]))

    infected = {start_node}
    history = [
        {
            "day": 0,
            "infected": sorted(infected),
            "newly_infected": [start_node],
            "propagation_edges": [],
        }
    ]

    probability = max(0.0, min(1.0, float(probability)))
    days = max(1, int(days))

    for day in range(1, days + 1):
        newly_infected = set()
        propagation_edges = []

        for source in sorted(infected):
            for target in sorted(graph.neighbors(source)):
                if target in infected or target in newly_infected:
                    continue
                if random.random() <= probability:
                    newly_infected.add(target)
                    propagation_edges.append({"source": source, "target": target})

        infected.update(newly_infected)
        history.append(
            {
                "day": day,
                "infected": sorted(infected),
                "newly_infected": sorted(newly_infected),
                "propagation_edges": propagation_edges,
            }
        )

    return {
        "history": history,
        "total_days": days,
        "total_nodes": len(node_ids),
    }


@app.route("/")
def index():
    return send_file(os.path.join(BASE_DIR, "index.html"))


@app.post("/api/parse_csv")
def parse_csv():
    upload = request.files.get("file")
    if upload is None:
        return jsonify({"error": "ファイルを選択してください。"}), 400

    try:
        return jsonify(_parse_adjacency_matrix(_decode_upload(upload)))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/simulate")
def simulate():
    payload = request.get_json(silent=True) or {}
    try:
        result = _simulate(
            payload.get("nodes", []),
            payload.get("edges", []),
            str(payload.get("start_node", "")),
            payload.get("probability", 0.0),
            payload.get("days", 1),
        )
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
