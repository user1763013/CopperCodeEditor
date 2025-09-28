# ui/autosave_manager.py
import time
from core import AUTOSAVE_DIR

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