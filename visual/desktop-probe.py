from pathlib import Path
from PIL import ImageGrab
import ctypes, tkinter as tk, time
ctypes.windll.user32.SetProcessDPIAware()
root=tk.Tk();root.title('Nimbra isolated Windows capture probe');root.geometry('520x230+50+50');root.configure(bg='#18a9cf'); root.attributes('-topmost', True);root.update();time.sleep(1);root.update()
try:
    x,y=root.winfo_rootx(),root.winfo_rooty()
    image=ImageGrab.grab(bbox=(x+10,y+10,x+300,y+160)).convert('RGB')
    image.save(Path('windows-desktop-probe.png'))
    count=sum(1 for r,g,b in image.getdata() if g>130 and b>170 and r<80)
    print('Display',ctypes.windll.user32.GetSystemMetrics(0),ctypes.windll.user32.GetSystemMetrics(1),'probe visible pixels',count)
    assert count > 1000, 'Windows runner desktop is not visible to native capture'
finally:root.destroy()
