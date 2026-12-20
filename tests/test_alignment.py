"""Regression checks for frame-relative labels at publication size."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qgfig_style as QG
import matplotlib.pyplot as plt
from matplotlib.ticker import LogFormatterMathtext, NullFormatter


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        QG.setup()
        self.fig, self.w, self.h = QG.new_canvas(100, 131)
        self.addCleanup(plt.close, self.fig)
        self.mm = self.fig.dpi / 25.4

    def axis(self, top, letter):
        return QG.ax_mm(self.fig, self.w, self.h, 18, top, 65, 27, letter=letter)

    def test_mixed_tick_formats(self):
        a, b, c = [self.axis(y, key) for y, key in zip((7, 49, 91), "abc")]
        a.set(ylim=(-1250, 1250), ylabel="Signal")
        a.set_yticks([-1000, 0, 1000])
        b.set(yscale="log", ylim=(0.03, 30), ylabel="Density")
        b.set_yticks([0.1, 1, 10])
        b.yaxis.set_major_formatter(LogFormatterMathtext())
        c.set(yscale="log", ylim=(0.3, 3), ylabel="Relative\nerror (%)")
        c.set_yticks([0.5, 1, 2], ["0.5", "1", "2"])
        c.yaxis.set_minor_formatter(NullFormatter())
        c.set_xlabel("Time (s)")
        before = [ax.get_position().bounds for ax in (a, b, c)]
        with tempfile.TemporaryDirectory() as tmp:
            QG.verify_and_save(self.fig, Path(tmp) / "test", formats=("pdf",))
        self.assertEqual(before, [ax.get_position().bounds for ax in (a, b, c)])
        centers = []
        for ax in (a, b, c):
            title = ax.yaxis.label.get_window_extent()
            centers.append((title.x0 + title.x1) / (2 * self.mm))
            for tick in ax.get_yticklabels():
                self.assertLess(title.x1, tick.get_window_extent().x0)
        self.assertAlmostEqual(max(centers), min(centers), places=5)
        for axes, edge in [([a, c], "x1"), ([b], "x0")]:
            xs = [getattr(t.get_window_extent(), edge) for ax in axes for t in ax.get_yticklabels()]
            self.assertAlmostEqual(min(xs), max(xs), places=5)

    def test_letter_anchors(self):
        a = self.axis(7, "a")
        a.set_ylabel("Long title")
        QG.frameless_body_ax_mm(
            self.fig,
            self.w,
            self.h,
            18,
            49,
            65,
            27,
            body_xlim=(0, 1),
            body_ylim=(0, 1),
            full_xlim=(-0.1, 1.1),
            letter="b",
        )
        for text, top in zip(self.fig.texts, (7, 49)):
            x, y = text.get_position()
            self.assertAlmostEqual(x * self.w, 18 - 4.25)
            self.assertAlmostEqual((1 - y) * self.h, top - 1.25)
        self.assertEqual([t.get_text() for t in self.fig.texts], ["a", "b"])

    def test_shared_power_edge_and_secondary_axis(self):
        a, b = self.axis(7, "a"), self.axis(49, "b")
        for ax, labels in [(a, [r"$10^{-12}$", r"$10^{-1}$"]), (b, [r"$10^0$", r"$10^1$"])]:
            ax.set_yticks([0.25, 0.75], labels)
            ax.set_ylabel("Response")
        right = QG.add_right_axis(a, ticks=[0.2, 0.8], label="Secondary")
        self.fig.canvas.draw()
        ref = right.yaxis.label.get_window_extent().bounds
        QG.align_y_labels(self.fig)
        self.fig.canvas.draw()
        ticks = [t.get_window_extent() for ax in (a, b) for t in ax.get_yticklabels()]
        self.assertAlmostEqual(max(t.x0 for t in ticks), min(t.x0 for t in ticks))
        self.assertLess(max(t.x1 for t in ticks), a.bbox.x0)
        self.assertEqual(right.yaxis.label.get_window_extent().bounds, ref)

    def test_explicit_offsets(self):
        ax = self.axis(7, "a")
        ax.set_ylabel("Signal")
        ax.set_xticks([0.25, 0.75])
        QG.align_y_labels(self.fig, axes=[ax], title_offset_mm=10.0)
        with tempfile.TemporaryDirectory() as tmp:
            QG.verify_and_save(self.fig, Path(tmp) / "manual", formats=("pdf",), align_y=False)
        title = ax.yaxis.label.get_window_extent()
        self.assertAlmostEqual((ax.bbox.x0 - (title.x0 + title.x1) / 2) / self.mm, 10.0)
