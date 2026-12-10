import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7.2, 6.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 10.2); ax.axis("off")

def box(x, y, text, w=4.2, h=0.9, fc="#eef3f8"):
    ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec="#33556f", lw=1))
    ax.text(x, y, text, ha="center", va="center", fontsize=8.6)

def arrow(x1, y1, x2, y2, label=""):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", color="#333333"))
    if label:
        ax.text((x1 + x2) / 2 + 0.12, (y1 + y2) / 2, label, fontsize=8, va="center")

box(3, 9.6, "Saved reference list of one publication")
box(3, 8.2, "Read DOIs from each reference;\nremove punctuation and query strings")
box(7.9, 8.2, "No DOI, or DOI broken off:\nreported, nothing sent", w=3.6, fc="#f6f0e6")
box(3, 6.6, "Crossref REST API (batches of 40):\nupdate notices and title")
box(3, 4.6, "Notice or marked title:\nretracted / concern / corrected / other\nOtherwise: no notice found", h=1.3)
box(7.9, 6.6, "DOI not returned:\ndoi.org registration agency", w=3.6)
box(7.9, 4.6, "Does not exist: DOI not found\nOther registry: not checked\nCrossref: look up singly", w=3.6, h=1.3)
box(5.2, 2.4, "Any lookup that fails or runs out of time:\ncould not be checked", w=5.6, fc="#fbeaea")
box(5.2, 0.8, "One status per reference (the most urgent), shown to the editor", w=7.6)
arrow(3, 9.15, 3, 8.65); arrow(5.1, 8.2, 6.1, 8.2); arrow(3, 7.75, 3, 7.05)
arrow(3, 6.15, 3, 5.25, "returned"); arrow(5.1, 6.6, 6.1, 6.6); arrow(7.9, 6.15, 7.9, 5.25)
arrow(2.2, 3.95, 2.2, 1.25); arrow(8.4, 3.95, 8.4, 1.25); arrow(5.2, 1.95, 5.2, 1.25)
fig.savefig(pathlib.Path(__file__).with_name("figure1_pipeline.png"), dpi=400, bbox_inches="tight")
