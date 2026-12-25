"""Spielt 35 Sekunden lang eine Kamera auf 127.0.0.1. Dazu: python needlecam.py --test 127.0.0.1"""
import socket,io,time,select,random,struct
from PIL import Image,ImageDraw
c=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);c.bind(("127.0.0.1",61500))
v=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);v.bind(("127.0.0.1",61501))
p=None;n=0;end=time.time()+35;cmds=set()
while time.time()<end:
    for s in select.select([c,v],[],[],0.05)[0]:
        d,a=s.recvfrom(999);cmds.add(d.hex())
        if s is c and d==b"\x10\x01": c.sendto(b'\x01{"battery_percentage":77,"battery_charging":true}',a)
        if s is v: p=a if d==b"\x20\x01" else None
    if p:
        im=Image.effect_noise((640,480),20).convert("RGB");ImageDraw.Draw(im).text((200,200),f"TEST {n}",fill="red",font_size=70)
        b=io.BytesIO();im.save(b,"JPEG",quality=40);b=b.getvalue();k=[b[i:i+1204] for i in range(0,len(b),1204)]
        o=list(range(len(k)));random.shuffle(o)
        for i in o: v.sendto(bytes([n%256,i,len(k)])+struct.pack("<f",-60)+bytes(17)+k[i],p)
        n+=1
print("gesendet",n,"Kommandos",sorted(cmds))
