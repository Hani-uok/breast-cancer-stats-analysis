import os,sys,ctypes,time
ctypes.windll.user32.SetProcessDPIAware()
from pathlib import Path
from PIL import ImageGrab
from app import App
root=App();root.update_idletasks();root.update();root.lift();root.update()
Path("screenshots").mkdir(exist_ok=True)
for i,name in enumerate(["data_explorer","descriptive_visuals","probability_calculator","hypothesis_lab"]):
    root.nb.select(i);root.update_idletasks();root.update();time.sleep(0.35);root.update()
    try:
        x,y=root.winfo_rootx(),root.winfo_rooty()
        ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height())).save("screenshots/"+name+".png")
    except Exception as e: print("Screenshot failed:",e)
    print("Tab tested:",name)
root.destroy()


