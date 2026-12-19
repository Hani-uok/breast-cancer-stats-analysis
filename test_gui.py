import sys
import ctypes
import time
from pathlib import Path
from PIL import ImageGrab
from app import App

ctypes.windll.user32.SetProcessDPIAware()

capture = "--screenshots" in sys.argv

root = App()

if capture:
    root.attributes("-topmost", True)
    root.state("zoomed")
    Path("screenshots").mkdir(exist_ok=True)

root.update()

for i, name in enumerate([
    "data_explorer",
    "descriptive_visuals",
    "probability_calculator",
    "hypothesis_lab"
]):
    root.nb.select(i)
    root.update()
    time.sleep(0.5)

    if capture:
        window_id = int(root.wm_frame(), 0)
        ImageGrab.grab(window=window_id).save(
            "screenshots/" + name + ".png"
        )

    print("Tab tested:", name)
from tkinter import ttk
from tempfile import TemporaryDirectory
from unittest.mock import patch
import pandas as pd

root.nb.select(0)
tab = root.nb.nametowidget(root.nb.tabs()[0])
controls = tab.winfo_children()[0].winfo_children()

diagnosis = next(w for w in controls if isinstance(w, ttk.Combobox))
apply_button = next(w for w in controls if isinstance(w, ttk.Button) and w.cget("text") == "Apply")
export_button = next(w for w in controls if isinstance(w, ttk.Button) and w.cget("text") == "Export CSV")

diagnosis.set("Benign")
apply_button.invoke()

with TemporaryDirectory() as folder:
    path = Path(folder) / "test_export.csv"

    with patch("app.filedialog.asksaveasfilename", return_value=str(path)):
        with patch("app.messagebox.showinfo"):
            export_button.invoke()

    records = pd.read_csv(path)
    assert records.shape == (357, 31)
    assert records["diagnosis"].eq("Benign").all()

print("CSV export test passed.")
root.destroy()


