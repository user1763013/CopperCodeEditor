# ui/status_manager.py
from core import nice_path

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
    mw.pathLabel.setText(nice_path(td.path))

def mark_dirty(mw):
    td = mw.current_tabdata()
    if not td:
        return
    td.is_dirty = True
    mw.set_tabdata(mw.tabs.currentIndex(), td)
    update_status(mw)