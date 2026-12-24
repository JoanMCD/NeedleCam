"""Erzeugt icon.png und icon.ico aus icon.svg. Im Projektordner aufrufen: python entwicklung/symbol_erzeugen.py"""
import sys, tempfile; from PySide6.QtGui import QImage,QPainter,QGuiApplication; from PySide6.QtSvg import QSvgRenderer; from PIL import Image
T=tempfile.mkdtemp(); a=QGuiApplication([]); r=QSvgRenderer("icon.svg"); g=[]
for n in (512,256,128,64,48,32,24,16):
    i=QImage(n,n,QImage.Format.Format_ARGB32); i.fill(0); p=QPainter(i); p.setRenderHint(QPainter.RenderHint.Antialiasing); r.render(p); p.end(); i.save(f"{T}/i{n}.png")
I=lambda n:Image.open(f"{T}/i{n}.png").convert("RGBA")
I(256).save("icon.png",optimize=True); I(256).save("icon.ico",append_images=[I(n) for n in (128,64,48,32,24,16)],sizes=[(n,n) for n in (256,128,64,48,32,24,16)])
