"""Prüft Erkennung, Verbindungsablauf und die Teile für Windows, Linux und macOS mit Attrappen. Läuft unter Linux."""
import pathlib, sys, tempfile
sys.dont_write_bytecode = True
ORDNER = pathlib.Path(__file__).resolve().parent.parent; TMP = tempfile.mkdtemp()
sys.path.insert(0, str(ORDNER))
import sys,time,threading,ctypes,struct
sys.argv=["x"]
import plattform_windows as w, needlecam as o, plattform as q; o.LOG=None; o.uebersetzt=o.uebersetzer("de")
L=lambda *a:None
FEHLER=[]
def erw(n,i,s): (print("OK  " if i==s else "FEHL",n,i), FEHLER.append(n) if i!=s else 0)
# BSS-Liste im Speicher nachbauen
def bau(e):
    b=bytearray(8+len(e)*ctypes.sizeof(w.BSS)); ies=b""
    for i,(n,mac,r,ts,ie) in enumerate(e):
        x=w.BSS(); x.ssid.len=len(n); x.ssid.b[:len(n)]=n.encode(); x.bssid[:]=bytes.fromhex(mac); x.rssi=r; x.host_ts=ts
        x.ie_off=len(b)+len(ies)-(8+i*ctypes.sizeof(w.BSS)); x.ie_len=len(ie); ies+=ie; b[8+i*ctypes.sizeof(w.BSS):8+(i+1)*ctypes.sizeof(w.BSS)]=bytes(x)
    struct.pack_into("<II",b,0,len(b)+len(ies),len(e)); return ctypes.create_string_buffer(bytes(b)+ies)
now=lambda d=0:int((time.time()+11644473600+d)*1e7); R=bytes([0,3,97,98,99,48,2,1,0])
buf=bau([("softish-665544","08e891445566",-40,now(),R),("Heimnetz","aabbccddeeff",-30,now(),R),("softish-332211","08e891112233",-60,now(-100),bytes([0,1,97]))])
g=w.bss_liste(ctypes.addressof(buf)); erw("Liste",[(a,b,c,e) for a,b,c,d,e in g],[(-40,"softish-665544","08e891445566",True),(-30,"Heimnetz","aabbccddeeff",True),(-60,"softish-332211","08e891112233",False)])
class FW:
    n=None
    def scan(s,name=None): s.n=name; s.t=time.time()
    def liste(s): return vor if not hasattr(s,"t") or time.time()-s.t<.6 else nach
def neu():
    p=object.__new__(w.Plattform); p.wlan,_,p.wpa2,p.alt,p.log=FW(),q.ist_kamera,{},None,print; return p
ev=threading.Event(); A=(-40,"softish-665544","08e891445566",777,True); B=(-60,"softish-332211","08e891112233",12345,False)
vor,nach=[B],[A,B]; p=neu(); erw("neue ja, alte nein",p.netze(ev,"softish-665544"),{"softish-665544":"08e891445566"}); erw("gezielt",p.wlan.n,"softish-665544")
nach=[B[:3]+(3,False)]; p=neu(); erw("Uhr falsch, trotzdem neu",(p.netze(ev),p.wpa2),({"softish-332211":"08e891112233"},{"softish-332211":False}))
nach=[B]; erw("nur alte",neu().netze(ev),{})
import xml.dom.minidom as X; X.parseString(w.profil_xml("softish-665544","08e891445566")); print("OK   XML")
erw("GUID",w.guid_text(bytes(range(16))),"{03020100-0504-0706-0809-0A0B0C0D0E0F}")
# Ablauf von Net mit Attrappen
class BT:
    da=False
    def __init__(s): s.z=[]
    def finden(s): return {"softish-665544":1} if BT.da else {}
    def wecken(s,d): s.z.append("wecken"); FP.an=True; return True
    def suchen(s,a): pass
    def zu(s): pass
class FP:
    an=False; einz=True
    def __init__(s): s.bt=BT(); s.z=s.bt.z; s.wlan=type('W',(),{'karten':lambda s:[(b'',4)]})()
    def adapter(s): return True,s.einz
    def netze(s,st,name=None): time.sleep(.05); return {"softish-665544":"08e891445566"} if s.an else {}
    def verbinden(s,n,k,st): s.z.append(("verbinden",n,k)); return "192.168.1.100"
    def binden(s,x): pass
    def trennen(s): pass
class Sig:
    def __init__(s,n,f=None): s.n,s.f=n,f
    def emit(s,*a): ev_.append((s.n,*a)); s.f and s.f(*a)
ev_=[]
class U: pass
u=U(); u.s_status=Sig("status"); u.bild=lambda j:None; u.anzeige=lambda n:n
f=FP(); n=o.Net(u,f,100,None,[]); u.s_neu=Sig("neu",n.bekannt.append); u.s_kabel=Sig("kabel",lambda:setattr(n,"ohne_kabel",True)); u.s_ortung=Sig("ortung")
n.stop.wait=lambda t=0:n.stop.is_set() or (time.sleep(.02),False)[1]
n.stream=lambda:(f.z.append("stream"),n.stop.set()); BT.da=True; n.start(); n.join(10)
erw("Ablauf",f.z,["wecken",("verbinden","softish-665544","08e891445566"),"stream"]); erw("Fragen",[e[0] for e in ev_ if e[0]!="status"],["kabel","neu"])
def ko(st,name=None): raise q.KeineOrtung
f2=FP(); f2.netze=ko; f2.einz=False; ev_.clear(); m=o.Net(u,f2,1,None,[]); u.s_neu=Sig("neu"); m.stop.wait=n.stop.wait.__class__ and (lambda t=0:time.sleep(.01)); m.verbinden(); m.verbinden()
erw("Ortung einmal gefragt",sum(e[0]=="ortung" for e in ev_),1)

def au(st,name=None): raise q.WlanAus
f3=FP(); f3.netze=au; f3.einz=False; ev_.clear(); u.s_aus=Sig("aus"); m=o.Net(u,f3,1,None,[]); m.stop.wait=lambda t=0:time.sleep(.01); m.verbinden(); m.verbinden()
erw("WLAN aus einmal gefragt, nicht geweckt",(sum(e[0]=="aus" for e in ev_),f3.z),(1,[]))
for c,x in ((0x80342002,q.WlanAus),(5,q.KeineOrtung)):
    try: w.pruefe(c); erw("Code",c,x)
    except Exception as e: erw("Code",type(e),x)
w.pruefe(0)

A=(-40,"softish-332211","08e891112233",now(-2),True); vor=nach=[A]; erw("eben erst gesehen zählt",neu().netze(ev),{"softish-332211":"08e891112233"})
def md(q,c,off,g):
    d=ctypes.create_string_buffer(off+20); struct.pack_into("<I",d,off,g); b=ctypes.create_string_buffer(40); struct.pack_into("<II16xI4xQ",b,0,q,c,off+20,ctypes.addressof(d)); r=w.meldung(ctypes.addressof(b)); return r
erw("Meldung ACM",md(8,11,560,0x38002),(8,"Verbindungsversuch gescheitert",0x38002)); erw("Meldung MSM",md(16,10,576,7),(16,"abgemeldet",7)); erw("Meldung egal",md(8,7,560,1),None)

import plattform_mac as mac, socket as so
erw("Mac Gerät",mac.wlan_geraet("Hardware Port: Ethernet\nDevice: en1\nEthernet Address: x\n\nHardware Port: Wi-Fi\nDevice: en0\nEthernet Address: y"),"en0")
R=[]; A={"-listallhardwareports":"Hardware Port: Wi-Fi\nDevice: en0","-getairportpower":"Wi-Fi Power (en0): On","-n":"  gateway: 1.1.1.1\n  interface: en5","-setairportnetwork":"","getifaddr":"192.168.1.100"}
mac.lauf=lambda *a,t=0:(R.append(a),(0,A.get(a[1],"")))[1]; mac.time.sleep=lambda x:0
M=mac.Plattform(print); M.sichtbar=lambda n:True; M.bt.wlan={"softish-332211":"08e891112233","softish-665544":"08e891445566"}
ev2=threading.Event(); ev2.wait=lambda t=0:False
erw("Mac Adapter",M.adapter(),(True,False)); erw("Mac Netze",M.netze(ev2,"softish-332211"),{"softish-332211":"08e891112233"}); erw("Mac verbinden",M.verbinden("softish-332211","08e891112233",ev2),"192.168.1.100")
M.trennen(); erw("Mac zurück",[r[1:] for r in R[-3:]],[("-removepreferredwirelessnetwork","en0","softish-332211"),("-setairportpower","en0","off"),("-setairportpower","en0","on")])
A["-setairportnetwork"]="Could not find network"; erw("Mac nicht da",M.verbinden("x","y",threading.Event()),None); A["-getairportpower"]="Wi-Fi Power (en0): Off"
try: M.adapter(); erw("Mac aus",0,1)
except q.WlanAus: erw("Mac aus",1,1)
class Dv: name="softish-332211"
class Ad: local_name=None; rssi=-50; manufacturer_data={0x270f:bytes.fromhex("e707070b142d08e8911122337d00")}
B=q.Bluetooth(print); B.treffer(Dv,Ad); erw("Bluetooth-Passwort",(B.wlan,B.staerke),({"softish-332211":"08e891112233"},{"softish-332211":-50}))
import plattform_linux as l
erw("nmcli",l.wlan_kameras("70:Heimnetz:AA\\:BB\\:CC\\:DD\\:EE\\:FF\n40:softish-332211:08\\:E8\\:91\\:11\\:22\\:33\n60:softish-665544:08\\:E8\\:91\\:44\\:55\\:66\n"),{"softish-665544":"08e891445566","softish-332211":"08e891112233"})
import struct
import needlecam as nc
def kamerabild(w, a=nc.Assembler()): return a.add(bytes([1, 0, 1]) + struct.pack("<f", w) + bytes(17) + b"\xff\xd8bild\xff\xd9")
erw("Lagewinkel", (kamerabild(-117.5).winkel, kamerabild(-117.5) == b"\xff\xd8bild\xff\xd9"), (242.5, True)); erw("Winkel unsinnig", [kamerabild(x).winkel for x in (float("nan"), float("inf"), 1e9)], [None] * 3)
g = nc.Glatt(); g.neu(-268.0); [g.neu(89.0) for _ in range(30)]; erw("Winkel ueber den Umlauf", round(g.wert % 360) in (88, 89, 90), True)
g = nc.Glatt(); g.neu(0.0); erw("einzelner Sprung", (g.neu(90.0), g.neu(0.0)), (0.0, 0.0)); [g.neu(90.0) for _ in range(4)]; erw("echter Sprung", g.wert, 90.0)
def szene(x, hell=0):
    im = nc.Image.new("RGB", (640, 480), (40 + hell,) * 3); im.paste((160 + hell,) * 3, (x, 100, x + 200, 380)); return im
def ablauf(*teile):
    r, z, fotos = nc.Ruhe(), 100.0, []
    for dauer, bild in teile:
        for i in range(int(dauer * 20)):
            z += 0.05
            if r.neu(bild(i), z): fotos.append(round(z - 100, 1))
    return fotos
ruhig, weg = (lambda i: szene(50)), (lambda i: szene(i * 7 % 400))
erw("Automatik: ein Foto je Motiv", len(ablauf((8, ruhig), (2, weg), (8, lambda i: szene(300)))), 2)
erw("Automatik: gleiches Motiv nur einmal", len(ablauf((8, ruhig), (2, weg), (8, ruhig), (6, lambda i: szene(50 + i // 60 % 2 * 12)))), 1)
def mit_winkel(w):
    r = nc.Ruhe(); return sum(r.neu(szene(50 + i % 2 * 90), 100 + i * 0.5, w(i)) for i in range(20))
erw("Automatik: Sensor entscheidet mit", (mit_winkel(lambda i: 5.0), mit_winkel(lambda i: i * 15.0)), (1, 0))
erw("Automatik: Bewegung kein Foto", ablauf((8, weg)), []); erw("Automatik: Helligkeit egal", len(ablauf((8, lambda i: szene(50, i // 4)))), 1)
def still(w):
    s = nc.Still(); s.seit -= 100; [s.neu(w(i)) for i in range(200)]; return s.dauer() > 90
erw("Stillstand: liegt, in der Hand, Ausreißer, Umlauf, kein Sensor", [still(f) for f in (
    lambda i: 90 + i % 3 - 1.0, lambda i: i * 0.2, lambda i: 200.0 if i % 20 == 5 else 90.0, lambda i: (359.5 + i % 2) % 360, lambda i: None)], [True, False, True, True, False])
print("Fehler:", FEHLER or "keine"); sys.exit(bool(FEHLER))
