import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from networkx.algorithms.community import greedy_modularity_communities

# ----------------------------
# LOAD DATA
# ----------------------------

nodes_df = pd.read_csv("hampton_roads_tech_ecosystem_v1.csv")
edges_df = pd.read_csv("hampton_roads_relationships_v1.csv")

# Clean column names
nodes_df.columns = nodes_df.columns.str.strip().str.lower()
edges_df.columns = edges_df.columns.str.strip().str.lower()

print("Node columns:", list(nodes_df.columns))
print("Edge columns:", list(edges_df.columns))

# Clean important text fields
nodes_df["organization"] = nodes_df["organization"].str.strip()
nodes_df["sector"] = nodes_df["sector"].str.strip()

edges_df["source"] = edges_df["source"].str.strip()
edges_df["target"] = edges_df["target"].str.strip()

# ----------------------------
# BUILD GRAPH
# ----------------------------

G = nx.from_pandas_edgelist(
    edges_df,
    source="source",
    target="target",
    edge_attr=True
)

# Add sector info from nodes file
sector_lookup = dict(zip(nodes_df["organization"], nodes_df["sector"]))

for node in G.nodes():
    G.nodes[node]["sector"] = sector_lookup.get(node, "Unknown")

# ----------------------------
# NETWORK ANALYSIS
# ----------------------------

degree_centrality = nx.degree_centrality(G)
betweenness_centrality = nx.betweenness_centrality(G)

print("\nMost Connected Organizations (Degree Centrality):")
sorted_degree = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)

for org, score in sorted_degree:
    print(f"{org}: {score:.3f} | Sector: {G.nodes[org].get('sector', 'Unknown')}")

print("\nBridge Organizations (Betweenness Centrality):")
sorted_betweenness = sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)

for org, score in sorted_betweenness:
    print(f"{org}: {score:.3f} | Sector: {G.nodes[org].get('sector', 'Unknown')}")

# ----------------------------
# COMMUNITY DETECTION
# ----------------------------

communities = list(greedy_modularity_communities(G))

community_lookup = {}
for i, community in enumerate(communities):
    for node in community:
        community_lookup[node] = i

print("\nDetected Communities:")
for i, community in enumerate(communities):
    print(f"\nCommunity {i + 1}:")
    for node in sorted(community):
        print(f"  - {node}")

# ----------------------------
# COLOR MAP BY COMMUNITY
# ----------------------------

community_colors = [
    "skyblue",
    "lightgreen",
    "orange",
    "plum",
    "salmon",
    "khaki",
    "lightcoral",
    "turquoise"
]

node_colors = []
for node in G.nodes():
    community_id = community_lookup.get(node, 0)
    color = community_colors[community_id % len(community_colors)]
    node_colors.append(color)

# ----------------------------
# NODE SIZE BASED ON BETWEENNESS
# ----------------------------

node_sizes = []
for node in G.nodes():
    score = betweenness_centrality.get(node, 0)
    size = 1500 + (score * 20000)
    node_sizes.append(size)

# ----------------------------
# DRAW GRAPH
# ----------------------------

plt.figure(figsize=(16, 12))
pos = nx.spring_layout(G, seed=42)

nx.draw(
    G,
    pos,
    with_labels=True,
    node_color=node_colors,
    node_size=node_sizes,
    font_size=8
)

# Community legend
legend_handles = []
for i in range(len(communities)):
    color = community_colors[i % len(community_colors)]
    legend_handles.append(
        mpatches.Patch(color=color, label=f"Community {i + 1}")
    )

plt.legend(handles=legend_handles, loc="best")
plt.title("Hampton Roads Tech Ecosystem Map\n(Color = Community, Size = Bridge Influence)")
plt.show()