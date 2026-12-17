# GraphBuilderService.py
from pyvis.network import Network
import re
import pandas as pd
import networkx as nx
import math

from signnet.adapters.NetworkXAdapter import NetworkXAdapter
from signnet.models.SignedNetwork import SignedNetwork

from app.ui.AppStyle import AppStyle

class GraphBuilderService:
    """
    Executes graph-to-visual transformations and handles interactive HTML network generation.
    """
    def __init__(self):
        pass

    def _style_signed_edges(self, G) -> None:
        for _, _, data in G.edges(data=True):
            sign = int(data.get('sign', 1))
            data['color'] = (
                f"{AppStyle.EDGE_POSITIVE_HEX}"
                if sign > 0
                else f"{AppStyle.EDGE_NEGATIVE_HEX}"
            )
            data['dashes'] = sign < 0
            data['title'] = f"Relation: {sign}"
            data['weight'] = abs(sign)

    def _render_pyvis_html(self, G, directed: bool = False) -> str:
        net = Network(
            height="100%",
            width="100%",
            bgcolor="#ffffff",
            font_color="#000000", # type: ignore
            directed=directed,
        )  # type: ignore

        net.from_nx(G)
        net.toggle_physics(True)

        html_content = net.generate_html()
        html_content = re.sub(
            r'<script[^>]*src=["\']lib/bindings/utils\.js["\'][^>]*></script>',
            '',
            html_content,
        )

        responsive_css = """
        <style>
            html, body {
                height: 100% !important;
                width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
            }
            .card, .card-body, #mynetwork {
                height: 100% !important;
                width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                border: none !important;
            }
        </style>
        """
        return html_content.replace("</head>", f"{responsive_css}</head>")

    

    def build_network_html(self, network: SignedNetwork) -> str:
        """Transforms a canonical signed network into an interactive physics-based HTML visualization.

        Args:
            network (SignedNetwork): The fully initialized signed network domain model containing 
                the vertices and edges to visually represent.

        Returns:
            str: A compiled, standalone HTML and JavaScript string representing the physics-based graph view.
        """
        # Convert into NetworkX structure
        G = NetworkXAdapter.to_networkx(network)

        # Node label converting to strings
        for node in G.nodes():
            G.nodes[node]['label'] = str(node)

        self._style_signed_edges(G)

        return self._render_pyvis_html(G, directed=network.directed)

    @staticmethod
    def _compute_signed_layout(G: nx.Graph, scale: float = 520.0) -> dict:
        """Layout auf dem positiven Teilgraphen, damit Cluster und Konfliktlinien getrennt bleiben."""
        pos_graph = nx.Graph()
        pos_graph.add_nodes_from(G.nodes())
        for u, v, data in G.edges(data=True):
            if int(data.get('sign', 1)) > 0:
                pos_graph.add_edge(u, v)

        base_graph = pos_graph if pos_graph.number_of_edges() > 0 else G
        raw_pos = nx.spring_layout(base_graph, seed=42, k=1.4 / math.sqrt(max(len(G), 1)))
        return {
            node: (round(float(coords[0]) * scale, 1), round(float(coords[1]) * scale, 1))
            for node, coords in raw_pos.items()
        }

    def build_centrality_network_html(
        self,
        network: SignedNetwork,
        centrality_df: pd.DataFrame,
        metric_name: str,
        edge_filter: str = 'all',  # 'all' | 'positive' | 'negative'
        top_labels: int = 8,
        min_size: float = 8.0,
        max_size: float = 34.0,
    ) -> str:
        if metric_name not in centrality_df.columns:
            raise ValueError(f"Metric '{metric_name}' not found in centrality results.")

        G = NetworkXAdapter.to_networkx(network)
        positions = self._compute_signed_layout(G)

        raw_scores = centrality_df[metric_name].dropna()
        scores = {str(idx): float(val) for idx, val in raw_scores.items()}

        abs_values = [abs(scores.get(str(n), 0.0)) for n in G.nodes()]
        max_abs = max(abs_values) if abs_values else 0.0
        has_negative = any(scores.get(str(n), 0.0) < 0 for n in G.nodes())

        ranked = sorted(
            (str(n) for n in G.nodes()),
            key=lambda nid: abs(scores.get(nid, 0.0)),
            reverse=True,
        )
        hub_nodes = set(ranked[:top_labels])

        for node in G.nodes():
            node_id = str(node)
            val = scores.get(node_id, 0.0)
            norm = math.sqrt(abs(val) / max_abs) if max_abs > 0 else 0.0
            size = min_size + norm * (max_size - min_size)

            if has_negative:
                fill = AppStyle.EDGE_POSITIVE_HEX if val > 0 else (AppStyle.EDGE_NEGATIVE_HEX if val < 0 else '#cbd5e1')
            else:
                fill = AppStyle.EDGE_POSITIVE_HEX if norm > 0.6 else (AppStyle.EDGE_NEGATIVE_HEX if norm > 0.25 else '#cbd5e1')

            x, y = positions[node]
            G.nodes[node]['x'] = x
            G.nodes[node]['y'] = y
            G.nodes[node]['physics'] = False
            G.nodes[node]['size'] = round(size, 1)
            G.nodes[node]['color'] = {
                'background': fill,
                'border': '#0f172a' if node_id in hub_nodes else '#ffffff',
            }
            G.nodes[node]['borderWidth'] = 1.8 if node_id in hub_nodes else 0.8
            G.nodes[node]['label'] = node_id if node_id in hub_nodes else ''
            G.nodes[node]['font'] = {'size': 12, 'color': '#0f172a', 'face': 'Inter, sans-serif'}
            G.nodes[node]['title'] = f"{node_id}\n{metric_name}: {val:.4f}"

        edges_to_drop = []
        for u, v, data in G.edges(data=True):
            sign = int(data.get('sign', 1))
            if (edge_filter == 'positive' and sign <= 0) or (edge_filter == 'negative' and sign >= 0):
                edges_to_drop.append((u, v))
                continue
            is_pos = sign > 0
            data['color'] = {
                'color': f"{AppStyle.EDGE_POSITIVE_HEX}" if is_pos else f"{AppStyle.EDGE_NEGATIVE_HEX}",
            }
            data['dashes'] = not is_pos
            data['width'] = 1.0 if is_pos else 1.2
            data['title'] = f"Relation: {sign}"

        G.remove_edges_from(edges_to_drop)
        return self._render_pyvis_html(G, directed=network.directed)
