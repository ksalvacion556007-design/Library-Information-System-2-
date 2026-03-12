from PyQt6.QtWidgets import QComboBox
from PyQt6.QtGui import QPalette, QColor, QFontMetrics


def style_combobox(combo: QComboBox):
	"""Apply consistent dropdown selection/hover styling to a QComboBox."""
	# Guard against any widget/library differences — make best-effort styling
	try:
		# Prefer non-editable comboboxes for consistent popup rendering
		try:
			combo.setEditable(False)
		except Exception:
			pass
		# Base stylesheet for the combo and the popup list
		combo.setStyleSheet("""
			QComboBox { border: 1px solid #d1d5db; border-radius: 6px; padding: 6px 8px; background-color: white; }
			QComboBox QAbstractItemView { background-color: white; color: #111827; selection-background-color: #cfe8ff; }
			QComboBox QAbstractItemView::item { padding: 6px 10px; }
			QComboBox QAbstractItemView::item:hover { background: #e8f4ff; }
			QComboBox QAbstractItemView::item:selected { background: #cfe8ff; color: #003366; }
		""")
		# Tweak the popup view palette and style where available
		try:
			view = combo.view()
			pal = view.palette()
			pal.setColor(QPalette.ColorRole.Highlight, QColor('#cfe8ff'))
			pal.setColor(QPalette.ColorRole.HighlightedText, QColor('#003366'))
			pal.setColor(QPalette.ColorRole.Base, QColor('#ffffff'))
			pal.setColor(QPalette.ColorRole.Text, QColor('#111827'))
			view.setAutoFillBackground(True)
			view.setPalette(pal)
			# Ensure popup is wide enough for the widest item (avoid truncated text)
			try:
				fm = QFontMetrics(combo.font())
				maxw = 0
				for i in range(combo.count()):
					txt = combo.itemText(i) or ''
					w = fm.horizontalAdvance(str(txt))
					if w > maxw:
						maxw = w
				padding = 48
				scrollbar = 20
				# Cap popup width so it doesn't become overly wide on large screens
				max_popup = 360
				popup_w = max(combo.width(), maxw + padding + scrollbar)
				popup_w = min(popup_w, max_popup)
				# Ensure popup is at least as wide as the combo and not excessively wide
				try:
					view.setMinimumWidth(popup_w)
					view.setMaximumWidth(popup_w)
				except Exception:
					view.setMinimumWidth(popup_w)
			except Exception:
				pass
			# Also apply a stylesheet directly to the popup view to avoid native delegate issues
			try:
				view.setStyleSheet("""
					QAbstractItemView, QListView {
						background-color: white;
							color: #111827;
							selection-background-color: #cfe8ff;
							selection-color: #003366;
							outline: none;
					}
					QAbstractItemView::item { padding: 6px 10px; }
					QAbstractItemView::item:hover { background: #e8f4ff; }
					QAbstractItemView::item:selected { background: #cfe8ff; color: #003366; }
				""")
				try:
					view.setUniformItemSizes(True)
				except Exception:
					pass
			except Exception:
				pass
		except Exception:
			pass
	except Exception:
		pass


def style_table(table):
	"""Apply a consistent blue header + grid styling to a QTableWidget.
	This mirrors the fallback QSS used in views that previously called `style_table`.
	"""
	try:
		# Best-effort application; many views wrap this in try/except
		table.setStyleSheet("""
		QTableWidget {
			background: white;
			border: none;
			border-radius: 8px;
			gridline-color: #e8f2ff;
			font-size: 13pt;
		}
		QHeaderView::section {
			background: #1976d2;
			color: white;
			font-weight: bold;
			border: none;
			padding: 12px;
			font-size: 13pt;
		}
		QTableWidget::item {
			padding: 12px;
			border-bottom: 1px solid #eef2fb;
		}
		QTableWidget::item:alternate {
			background-color: #fbfcff;
		}
		""")
		# Ensure gridlines are visible for alignment
		try:
			table.setShowGrid(True)
		except Exception:
			pass
	except Exception:
		pass


def style_action_button(btn, role='default'):
	"""Apply a consistent color/icon style to action buttons.
	role: 'add' | 'update' | 'delete' | 'default'
	"""
	try:
		from PyQt6.QtGui import QFont
		from PyQt6.QtCore import Qt
		btn.setCursor(Qt.CursorShape.PointingHandCursor)
		btn.setFont(QFont(btn.font().family(), max(9, btn.font().pointSize())))
		btn.setFocusPolicy(btn.FocusPolicy.NoFocus)
		if role == 'add':
			btn.setStyleSheet("""
			QPushButton { border: none; border-radius: 6px; padding: 6px 12px; font-weight: 600; }
			QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:1 #15803d); color: white; }
			QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #13863e, stop:1 #116c33); }
			QPushButton:disabled { background-color: #d1d5db; color: #6b7280; }
			""")
		elif role == 'update':
			# Blue update/edit style
			btn.setStyleSheet("""
			QPushButton { border: none; border-radius: 6px; padding: 6px 12px; font-weight: 600; }
			QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd); color: white; }
			QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7); }
			QPushButton:disabled { background-color: #d1d5db; color: #6b7280; }
			""")
		elif role == 'delete':
			btn.setStyleSheet("""
			QPushButton { border: none; border-radius: 6px; padding: 6px 12px; font-weight: 600; }
			QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; }
			QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991b1b); }
			QPushButton:disabled { background-color: #f3f4f6; color: #9ca3af; border: 1px solid #e5e7eb; }
			""")
		else:
			# default neutral style
			btn.setStyleSheet("""
			QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 6px; padding: 6px 12px; }
			QPushButton:hover { background-color: #d1d5db; }
			""")
		# Ensure reasonable fixed height unless already set
		try:
			if btn.height() < 32:
				btn.setFixedHeight(32)
		except Exception:
			pass
	except Exception:
		pass


def style_header(label, *, color="#1e88e5", font_family="Arial", size=20, weight=None):
	"""Apply consistent header styling to QLabel instances used as page titles.

	- `color`: hex color string for title text
	- `font_family`: font family name
	- `size`: point size
	- `weight`: optional QFont.Weight
	"""
	try:
		from PyQt6.QtGui import QFont
		try:
			if weight is None:
				label.setFont(QFont(font_family, size, QFont.Weight.Bold))
			else:
				label.setFont(QFont(font_family, size, weight))
		except Exception:
			try:
				label.setFont(QFont(font_family, size))
			except Exception:
				pass
		try:
			label.setStyleSheet(f"color: {color};")
		except Exception:
			pass
	except Exception:
		pass

