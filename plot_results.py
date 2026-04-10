import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns

# High quality matplotlib
plt.rcParams["figure.dpi"] = 300
sns.set_theme(style="whitegrid")

df = pd.read_csv("results.csv")

# Extract family
def extract_family(name):
    if "bcrypt" in name:
        return "bcrypt"
    elif "Argon2" in name:
        return "Argon2"
    elif "PBKDF2" in name:
        return "PBKDF2"
    elif "SHA256" in name:
        return "SHA256"
    return "Other"

df["Family"] = df["Algorithm"].apply(extract_family)

# =====================================================
# 1️⃣ 3D SURFACE PLOT FOR ARGON2
# =====================================================

argon = df[df["Family"] == "Argon2"].copy()

argon["Memory_MB"] = argon["Algorithm"].str.extract(r'm(\d+)').astype(float) / 1024
argon["TimeCost"] = argon["Algorithm"].str.extract(r't(\d+)').astype(float)

pivot = argon.pivot_table(
    values="SEI",
    index="Memory_MB",
    columns="TimeCost",
    aggfunc="mean"
)

X = pivot.columns.values
Y = pivot.index.values
X, Y = np.meshgrid(X, Y)
Z = pivot.values

fig = plt.figure(figsize=(10,7))
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(X, Y, Z, cmap="viridis", edgecolor='k', alpha=0.8)

ax.set_title("Argon2 SEI 3D Surface")
ax.set_xlabel("Time Cost")
ax.set_ylabel("Memory (MB)")
ax.set_zlabel("SEI")

plt.tight_layout()
plt.savefig("argon2_surface.pdf")
plt.show()

# =====================================================
# 2️⃣ CONTOUR MAP
# =====================================================

plt.figure(figsize=(8,6))
contour = plt.contourf(X, Y, Z, cmap="viridis")
plt.colorbar(contour, label="SEI")

plt.title("Argon2 SEI Contour Map")
plt.xlabel("Time Cost")
plt.ylabel("Memory (MB)")

plt.tight_layout()
plt.savefig("argon2_contour.pdf")
plt.show()

# =====================================================
# 3️⃣ RADAR CHART (Multi-Metric Comparison)
# =====================================================

metrics = ["Avg_Time_sec", "Memory_MB", "Throughput_ops_per_sec", "SEI"]

# Normalize metrics
norm_df = df.copy()
for m in metrics:
    norm_df[m] = (df[m] - df[m].min()) / (df[m].max() - df[m].min())

top_configs = norm_df.sort_values("SEI", ascending=False).head(5)

fig = go.Figure()

for i, row in top_configs.iterrows():
    fig.add_trace(go.Scatterpolar(
        r=[row[m] for m in metrics],
        theta=metrics,
        fill='toself',
        name=row["Algorithm"]
    ))

fig.update_layout(
    polar=dict(radialaxis=dict(visible=True, range=[0,1])),
    title="Radar Chart: Top 5 Configurations"
)

fig.write_image("radar_chart.pdf")
fig.show()

# =====================================================
# 4️⃣ INTERACTIVE PLOTLY TRADEOFF PLOT
# =====================================================

fig2 = px.scatter(
    df,
    x="Avg_Time_sec",
    y="SEI",
    color="Family",
    size="Throughput_ops_per_sec",
    hover_data=["Algorithm"],
    log_x=True,
    log_y=True,
    title="Interactive Security-Performance Tradeoff"
)

fig2.write_image("interactive_tradeoff.pdf")
fig2.show()

print("\nAll advanced visualizations generated and exported as PDF.")
