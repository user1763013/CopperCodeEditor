# core/editor_widgets.py
from PyQt6.QtCore import Qt, QRect, QSize, QRegularExpression
from PyQt6.QtGui import (
    QColor, QFont, QPainter, QSyntaxHighlighter,
    QTextCharFormat, QTextCursor, QTextOption
)
from PyQt6.QtWidgets import QPlainTextEdit, QWidget, QTextEdit


# ---------- Syntax Highlighter ----------
class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent):
        super().__init__(parent)
        self._formats = {}

        def fmt(color_hex, bold=False):
            f = QTextCharFormat()
            f.setForeground(QColor(color_hex))
            if bold:
                f.setFontWeight(QFont.Weight.Bold)
            return f

        self._formats["keyword"] = fmt("#C678DD", True)
        self._formats["builtin"] = fmt("#56B6C2")
        self._formats["string"]  = fmt("#98C379")
        self._formats["comment"] = fmt("#7F848E")
        self._formats["number"]  = fmt("#D19A66")
        self._formats["defname"] = fmt("#E5C07B")

        keywords = [
            "def","class","return","if","elif","else","for","while","try","except","finally",
            "import","from","as","with","lambda","yield","pass","break","continue","global",
            "nonlocal","assert","raise","del","in","is","not","and","or"
        ]
        builtins = [
            "print","len","range","dict","list","set","tuple","int","float","str","bool",
            "type","isinstance","super","open","sum","min","max","abs","enumerate","zip"
        ]

        self._rules = [
            (QRegularExpression(r"\b(" + "|".join(keywords) + r")\b"), "keyword"),
            (QRegularExpression(r"\b(" + "|".join(builtins) + r")\b"), "builtin"),
            (QRegularExpression(r"#[^\n]*"), "comment"),
            (QRegularExpression(r"(?<!\\)('([^'\\]|\\.)*'|\"([^\"\\]|\\.)*\")"), "string"),
            (QRegularExpression(r"\b[0-9]+(\.[0-9]+)?\b"), "number"),
            (QRegularExpression(r"\bdef\s+([A-Za-z_][A-Za-z0-9_]*)"), "defname")
        ]

    def highlightBlock(self, text):
        for rx, key in self._rules:
            it = rx.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), self._formats[key])


# ---------- Line Number Area ----------
class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


# ---------- Code Editor ----------
class CodeEditor(QPlainTextEdit):
    def __init__(self, settings):
        super().__init__()
        self.settings = settings

        # Font and wrap
        font = QFont(self.settings.font_family(), self.settings.font_size())
        self.setFont(font)
        self.set_word_wrap(self.settings.word_wrap())

        # Line numbers
        self.lineNumberArea = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.update_line_number_area_width(0)
        self.highlight_current_line()

        # Syntax highlighting
        self.highlighter = PythonHighlighter(self.document())

    # ----- Line Number Area -----
    def line_number_area_width(self) -> int:
        digits = len(str(max(1, self.blockCount())))
        return 3 + self.fontMetrics().horizontalAdvance("9" * digits) + 8

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.lineNumberArea.scroll(0, dy)
        else:
            self.lineNumberArea.update(0, rect.y(), self.lineNumberArea.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.lineNumberArea.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.lineNumberArea)
        bg = QColor("#2B2D2E") if self.settings.theme() == "dark" else QColor("#EDEDED")
        painter.fillRect(event.rect(), bg)

        block = self.firstVisibleBlock()
        blockNumber = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(blockNumber + 1)
                painter.setPen(QColor("#ABB2BF") if self.settings.theme() == "dark" else QColor("#4D4D4D"))
                painter.drawText(0, top, self.lineNumberArea.width()-5, self.fontMetrics().height(),
                                 Qt.AlignmentFlag.AlignRight, number)
            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            blockNumber += 1

    # ----- Highlight Current Line -----
    def highlight_current_line(self):
        extraSelections = []
        if not self.isReadOnly():
            sel = QTextEdit.ExtraSelection()
            lineColor = QColor(40, 44, 52, 64) if self.settings.theme() == "dark" else QColor(200, 200, 255, 64)
            fmt = QTextCharFormat()
            fmt.setBackground(lineColor)
            sel.format = fmt
            sel.cursor = self.textCursor()
            sel.cursor.clearSelection()
            extraSelections.append(sel)
        self.setExtraSelections(extraSelections)

    # ----- Word Wrap -----
    def set_word_wrap(self, enabled: bool):
        self.setWordWrapMode(QTextOption.WrapMode.WordWrap if enabled else QTextOption.WrapMode.NoWrap)

    # ----- Cursor Helpers -----
    def get_cursor_pos(self) -> tuple[int, int]:
        c = self.textCursor()
        return (c.blockNumber(), c.columnNumber())

    def set_cursor_pos(self, line: int, col: int):
        c = self.textCursor()
        c.movePosition(QTextCursor.MoveOperation.Start)
        for _ in range(line):
            c.movePosition(QTextCursor.MoveOperation.Down)
        for _ in range(col):
            c.movePosition(QTextCursor.MoveOperation.Right)
        self.setTextCursor(c)