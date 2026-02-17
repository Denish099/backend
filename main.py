from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from collections import defaultdict

app = FastAPI()

# ✅ CORS CONFIG (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend (localhost:3000)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ✅ Request Schema
class Pipeline(BaseModel):
    nodes: List[Dict]
    edges: List[Dict]


@app.get("/")
def read_root():
    return {"Ping": "Pong"}


# ✅ DAG CHECK FUNCTION
def is_dag(nodes, edges):
    graph = defaultdict(list)

    # Build adjacency list
    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        graph[source].append(target)

    visited = set()
    recursion_stack = set()

    def dfs(node):
        if node in recursion_stack:
            return False  # cycle detected

        if node in visited:
            return True

        visited.add(node)
        recursion_stack.add(node)

        for neighbor in graph[node]:
            if not dfs(neighbor):
                return False

        recursion_stack.remove(node)
        return True

    for node in nodes:
        node_id = node.get("id")
        if node_id not in visited:
            if not dfs(node_id):
                return False

    return True


# ✅ MAIN ENDPOINT
@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):
    nodes = pipeline.nodes
    edges = pipeline.edges

    num_nodes = len(nodes)
    num_edges = len(edges)
    dag_status = is_dag(nodes, edges)

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag_status,
    }
