# ui/status_autosave.py
import time
from core import AUTOSAVE_DIR

def update_status(mw):
    td = mw.current_tabdata()
    if not td:
        mw.pathLabel.setText("")
        mw.cursorLabel.setText("")
        return
    line, col = td.widget.get_cursor_pos()
    mw.cursorLabel.setText(f"Ln {line+1}, Col {col+1}")
    title = td.path.name if td.path else "Untitled"
    if td.is_dirty:
        title = "*" + title
    if mw.tabs.currentIndex() >= 0:
        mw.tabs.setTabText(mw.tabs.currentIndex(), title)
    mw.pathLabel.setText(str(td.path) if td.path else "Untitled")

def mark_dirty(mw):
    td = mw.current_tabdata()
    if not td:
        return
    td.is_dirty = True
    mw.set_tabdata(mw.tabs.currentIndex(), td)
    update_status(mw)

def autosave_all(mw):
    for i in range(mw.tabs.count()):
        td = mw.tabdata_at(i)
        if not td:
            continue
        content = td.widget.toPlainText()
        autosave_path = td.autosave_path
        if autosave_path is None:
            autosave_path = AUTOSAVE_DIR / f"autosave_{int(time.time()*1000)}_{i}.txt"
        try:
            autosave_path.write_text(content, encoding="utf-8")
        except Exception:
            pass
        td.autosave_path = autosave_path
        mw.set_tabdata(i, td)

def restore_session(mw):
    # Placeholder: load mw.session.data and reopen tabs if desired
    pass