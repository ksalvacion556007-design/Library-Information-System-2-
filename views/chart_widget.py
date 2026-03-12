#chart_widget.py

from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtGui import QPainter, QColor, QFont
from PyQt6.QtCore import Qt, QSize


def _make_matplotlib_widget():
    try:
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
        from matplotlib.figure import Figure
    except Exception:
        return None

    class MatplotlibChartWidget(QWidget):
        def __init__(self, parent=None):
            super().__init__(parent)
            self.figure = Figure(figsize=(6.5, 3.5), dpi=100)
            self.canvas = FigureCanvas(self.figure)
            self.ax = self.figure.add_subplot(111)
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(self.canvas)

        def set_data(self, librarians: int, students: int, faculties: int, labels=None):
            self.ax.clear()
            labels = labels or ['Librarians', 'Students', 'Faculty']
            vals = [int(librarians or 0), int(students or 0), int(faculties or 0)]
            # Use blue shades for all bars to match dashboard cards
            colors = ['#0d6efd', '#0b5ed7', '#0a58ca']
            bars = self.ax.bar(labels, vals, color=colors)
            max_val = max(max(vals), 1)
            self.ax.set_ylim(0, max_val * 1.2)
            for bar, v in zip(bars, vals):
                height = bar.get_height()
                # place value label slightly above the bar and ensure it is not clipped
                self.ax.annotate(
                    str(v),
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 8),
                    textcoords="offset points",
                    ha='center',
                    va='bottom',
                    clip_on=False
                )
            self.ax.set_facecolor('#ffffff')
            self.figure.tight_layout()
            try:
                self.canvas.draw()
            except Exception:
                pass

    return MatplotlibChartWidget


def _make_legacy_widget():
    class LegacyChartWidget(QWidget):
        def __init__(self, parent=None):
            super().__init__(parent)
            self.librarians = 0
            self.students = 0
            self.faculties = 0
            self.labels = ['Librarians', 'Students', 'Faculty']
            self.setMinimumHeight(240)

        def sizeHint(self) -> QSize:
            return QSize(760, 260)

        def set_data(self, librarians: int, students: int, faculties: int, labels=None):
            self.librarians = int(librarians or 0)
            self.students = int(students or 0)
            self.faculties = int(faculties or 0)
            if labels:
                try:
                    self.labels = list(labels)
                except Exception:
                    pass
            self.update()

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            w = self.width()
            h = self.height()
            painter.fillRect(0, 0, w, h, QColor('#ffffff'))
            left_margin = 60
            right_margin = 20
            top_margin = 16
            bottom_margin = 48
            chart_w = w - left_margin - right_margin
            chart_h = h - top_margin - bottom_margin
            counts = [self.librarians, self.students, self.faculties]
            labels = getattr(self, 'labels', ['Librarians', 'Students', 'Faculty'])
            # Use blue shades for all bars to match dashboard cards
            colors = [QColor('#0d6efd'), QColor('#0b5ed7'), QColor('#0a58ca')]
            max_count = max(counts) if max(counts) > 0 else 1

            painter.setPen(QColor('#e6eef7'))
            num_grid = 4
            for i in range(num_grid + 1):
                y = top_margin + int(i * (chart_h / num_grid))
                painter.drawLine(left_margin, y, left_margin + chart_w, y)

            painter.setPen(QColor('#0b1226'))
            painter.setFont(QFont('Poppins', 8))
            for i in range(num_grid + 1):
                val = int(max_count * (1 - i / num_grid))
                y = top_margin + int(i * (chart_h / num_grid))
                painter.drawText(6, y + 4, str(val))

            n = len(counts)
            gap = 24
            bar_area_w = chart_w - (n + 1) * gap
            bar_w = int(bar_area_w / n) if bar_area_w > 0 else int(chart_w / (n * 2))
            start_x = left_margin + gap

            for idx, val in enumerate(counts):
                x = start_x + idx * (bar_w + gap)
                normalized = val / max_count if max_count > 0 else 0
                bar_h = int(normalized * chart_h)
                y = top_margin + (chart_h - bar_h)

                painter.setBrush(colors[idx])
                painter.setPen(colors[idx])
                painter.drawRect(x, y, bar_w, bar_h)

                painter.setPen(QColor('#0b1226'))
                # draw the value above the bar; ensure it doesn't go beyond the top margin
                text_y = y - 10
                min_text_y = top_margin + 8
                if text_y < min_text_y:
                    # if there's not enough room above, place it just above the bar baseline
                    text_y = y + 12
                painter.drawText(
                    x, text_y, bar_w, 12,
                    Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
                    str(val)
                )

                painter.setFont(QFont('Poppins', 9))
                painter.drawText(
                    x - 8, top_margin + chart_h + 6, bar_w + 16, 30,
                    Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                    labels[idx]
                )

            painter.end()

    return LegacyChartWidget


_Matplotlib = _make_matplotlib_widget()
ChartWidget = _Matplotlib or _make_legacy_widget()

__all__ = ["ChartWidget"]
