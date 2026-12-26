"""Prüft die Oberfläche gegen nachgebildete_kamera.py (wird selbst gestartet). Aufruf: python entwicklung/test_oberflaeche.py
Einstellungen und Fotos liegen in einem Temp-Ordner. Braucht einen Bildschirm oder QT_QPA_PLATFORM=offscreen."""
import pathlib, sys, tempfile
sys.dont_write_bytecode = True
ORDNER = pathlib.Path(__file__).resolve().parent.parent; TMP = tempfile.mkdtemp()
sys.path.insert(0, str(ORDNER))
import subprocess
KAM = subprocess.Popen([sys.executable, str(ORDNER / "entwicklung/nachgebildete_kamera.py")])
import sys, os, time, threading
sys.argv=["x","--test","127.0.0.1"]
import needlecam as o; o.LOG=None; o.uebersetzt=o.uebersetzer("de")
from PySide6.QtCore import Qt,QTimer,QPoint
from PySide6.QtWidgets import QApplication,QMessageBox
from PySide6.QtTest import QTest
o.DATEN=o.pathlib.Path(TMP+"/d"); o.FOTOS=o.pathlib.Path(TMP+"/f"); o.DATEN.mkdir()
(o.DATEN/"einstellungen.json").write_text('{"je_kamera":{"":{"dreh":270}}}')
app=QApplication(sys.argv); app.setQuitOnLastWindowClosed(False); u=o.UI(None); auf=[]; u.oeffnen=lambda p:auf.append(p)
from PySide6.QtCore import QEventLoop
def warte(ms):
    l=QEventLoop(); QTimer.singleShot(ms,l.quit); l.exec()
n=lambda:len(list(o.FOTOS.glob("*.jpg"))); L=lambda *a:print(*a,flush=True); w=warte; LB=Qt.MouseButton.LeftButton
FEHLER=[]
def erw(name,ist,soll): (L("OK  " if ist==soll else "FEHL",name,ist), FEHLER.append(name) if ist!=soll else 0)
w(3000); u.activateWindow()
erw("Bilder laufen",u.net.frames>20,True); L(u.lab.text())
erw("Akku voll",u.akku_lab.text(),"Akku 77 % ⚡"); erw("Statuszeile ohne Akku","Akku" in u.lab.text(),False)
QTest.keyClick(u,Qt.Key.Key_Space); erw("Leertaste",n(),1)
QTest.mouseClick(u.area,LB); w(800); erw("Klick",n(),2)
QTest.mouseClick(u.area,LB); QTest.mouseDClick(u.area,LB); w(900); erw("Doppelklick kein Foto",n(),2); erw("Vollbild",(u.isFullScreen(),u.leiste.isVisible(),u.bar.isVisible()),(True,False,False))
QTest.keyClick(u,Qt.Key.Key_Space); erw("Foto im Vollbild",(n(),u.leiste.isVisible()),(3,False))
QTest.keyClick(u,Qt.Key.Key_Escape); w(100); erw("Esc",(u.isFullScreen(),u.leiste.isVisible()),(False,True))
u.ausgleich_schalten(True); w(600); erw("Ausgleich: Winkel", round(u.area.winkel) % 360, 300); k0=n(); u.foto(); a=o.fotos_neueste()[0]; erw("Ausgleich: Foto gedreht", (n()-k0, o.Image.open(a).size[1] > 700), (1, True)); a.unlink()
u.drehen(); w(400); erw("Ausgleich: von Hand zusaetzlich", (round(u.area.winkel) % 360, u.von()["dreh"], u.von()["dreh_ausgleich"]), (210, 270, 270)); u.grab().save(TMP+"/ausgleich.png")
u.lage_schalten(True); w(300); erw("Lagezeiger mit Ausgleich", round(u.area.taster) % 360, 330); u.grab().save(TMP+"/lage.png"); u.lage_schalten(False)
u.ausgleich_schalten(False); w(400); erw("Ausgleich aus", (u.area.winkel, u.dreh), (None, 270))
for _ in range(6): u.foto(); w(60)
erw("Leiste",(n(),u.fotos.count()),(9,6)); w(300); u.grab().save(TMP+"/bild.png")
sorted(o.FOTOS.glob("*.jpg"))[-1].unlink(); w(700)
erw("gelöscht",u.fotos.itemAt(0).widget().toolTip(),sorted(o.FOTOS.glob("*.jpg"))[-1].name)
erw("Format",o.Image.open(sorted(o.FOTOS.glob("*.jpg"))[0]).size,(480,640))
M0=u.foto_menue(o.fotos_neueste()[0]); M0.actions()[0].trigger(); u.verzeichnis(); erw("öffnen",len(auf),2)
# Foto gross zeigen
auf_an=lambda:(u.ansicht is not None,u.area.foto is not None); mini=lambda i=0:u.fotos.itemAt(i).widget().click(); k0=n()
mini(1); w(1500); erw("groß, bleibt bei ruhiger Kamera",(auf_an(),u.ansicht==o.fotos_neueste()[1]),((True,True),True)); u.grab().save(TMP+"/ansicht.png")
mini(0); erw("anderes Foto",u.ansicht==o.fotos_neueste()[0],True); mini(0); erw("nochmal Klick: zurück",auf_an(),(False,False))
mini(); QTest.mouseClick(u.area,LB); w(800); erw("Klick ins Bild: zurück ohne Foto",(auf_an(),n()),((False,False),k0))
mini(); QTest.mouseClick(u.area,LB); QTest.mouseDClick(u.area,LB); w(700); erw("Doppelklick: Foto im Vollbild",(auf_an()[0],u.isFullScreen()),(True,True))
QTest.keyClick(u,Qt.Key.Key_Escape); erw("Esc: erst Livebild",(auf_an()[0],u.isFullScreen()),(False,True)); QTest.keyClick(u,Qt.Key.Key_Escape); w(100); erw("Esc: dann Fenster",u.isFullScreen(),False)
mini(); w(700); u.ansicht_ruhe.ref=o.Image.linear_gradient("L").resize((64,48)); w(1000); erw("Bewegung: zurück",auf_an(),(False,False))
mini(); QTest.keyClick(u,Qt.Key.Key_Space); erw("Leertaste: Foto und zurück",(auf_an(),n()),((False,False),k0+1)); o.fotos_neueste()[0].unlink(); w(500)
mini(5); x=u.ansicht; y=x.read_bytes(); x.unlink(); w(700); erw("gelöscht: zurück",auf_an(),(False,False)); x.write_bytes(y); os.utime(x,(1e9,1e9)); w(500)
u.neue_kamera("softish-abc123"); w(100); m=u.findChild(QMessageBox); [b.click() for b in m.buttons() if b.text()=="Ja"]; w(100)
erw("neue Kamera",(u.net.bekannt,u.combo.count()),(["softish-abc123"],2))
erw("neue Kamera gleich gespeichert",o.json.loads((o.DATEN/"einstellungen.json").read_text())["kameras"],["softish-abc123"])
u.regler.setValue(40); u.drehen(); w(400); c=o.json.loads((o.DATEN/"einstellungen.json").read_text()); erw("gespeichert",(c["led"],c["kameras"],c["je_kamera"][""]["dreh"]),(40,["softish-abc123"],180))
# Kontextmenü
import time as _t
f=o.fotos_neueste()[1]; m0=f.stat().st_mtime_ns; g0=o.Image.open(f).size; M=u.foto_menue(f); tx=[a.text() for a in M.actions() if a.text()]; erw("Menü",tx,["Öffnen","Nach links drehen","Nach rechts drehen","Spiegeln","Ausschneiden","Kopieren","Umbenennen …","Löschen"]); A={a.text():a for a in M.actions()}
A["Nach links drehen"].trigger(); erw("gedreht, Zeit gleich",(o.Image.open(f).size,f.stat().st_mtime_ns==m0),(g0[::-1],True))
q=o.Image.new("RGB",(80,40),"red"); q.paste("blue",(0,0,40,40)); q.save(f,quality=95); os.utime(f,ns=(m0,m0))
A["Spiegeln"].trigger(); erw("gespiegelt",o.Image.open(f).getpixel((5,5))[0]>200,True)
A["Nach rechts drehen"].trigger(); erw("rechts: links(rot) nach oben",(o.Image.open(f).size,o.Image.open(f).getpixel((5,5))[0]>200),((40,80),True))
A["Ausschneiden"].trigger(); d=app.clipboard().mimeData(); erw("Ausschneiden",bytes(d.data("x-special/gnome-copied-files")).decode(),"cut\n"+f.as_uri())
A["Kopieren"].trigger(); d=app.clipboard().mimeData(); erw("Kopieren",(bytes(d.data("x-special/gnome-copied-files"))[:5],d.hasImage()),(b"copy\n",True))
o.QInputDialog.getText=staticmethod(lambda *a,**k:("Lötstelle/ Ä*1 ",True)); A["Umbenennen …"].trigger(); f2=f.with_name("Lötstelle Ä1.jpg"); erw("umbenannt, Reihenfolge bleibt",(f2.exists(),f.exists(),o.fotos_neueste()[1].name),(True,False,f2.name))
f3=o.fotos_neueste()[0]; u.foto_umbenennen(f3); erw("Name schon da",(f3.exists(),"gibt es schon" in u.lab.text()),(True,True))
o.QFile=type("Q",(),{"moveToTrash":staticmethod(lambda p:(os.unlink(p),True)[1])}); k=n(); u.foto_loeschen(f2); erw("gelöscht",(f2.exists(),n()),(False,k-1)); L("    ",u.lab.text())
# Kameras, Ton
u.info(); w(150); m=[x for x in u.findChildren(QMessageBox) if x.isVisible()][-1]; k0=len(auf); m.grab().save(TMP+"/info.png"); erw("Info",(o.VERSION in m.text(),"nicht gewerbliche" in m.informativeText()),(True,True)); [b.click() for b in m.buttons() if b.text()=="Lizenz anzeigen"]; w(50); erw("Lizenz",str(auf[-1]).endswith("LICENSE.md") and auf[-1].exists(),True);
u.menue_fuellen(); T0=[a.text() for a in u.menue.actions() if a.text()]; erw("Menü ☰",T0,["Automatikfoto, wenn das Bild 3 Sekunden ruhig ist","Einstellungen …","Über NeedleCam …"])
# Fenster mit (x) schliessen
offen=lambda:[x for x in u.findChildren(o.QDialog) if x.isVisible()]
for nm,f in (("Info",u.info),("Einstellungen",u.einstellungen),("Neue Kamera",lambda:u.neue_kamera("softish-999999")),("Kabel",u.frage_kabel)):
    f(); w(60); a0=len(offen()); [x.close() for x in offen()]; w(60); erw("(x) schließt "+nm,(a0,len(offen())),(1,0))
erw("(x) ist kein Ja",("softish-999999" in u.net.bekannt,u.net.ohne_kabel),(False,None))
# Einstellungen
u.einstellungen(); w(150); D=[x for x in u.findChildren(o.QDialog) if x.isVisible() and not isinstance(x,QMessageBox)][-1]; D.grab().save(TMP+"/einstellungen.png")
H={x.text():x for x in D.findChildren(o.QCheckBox)}; erw("Seite: Haken",[(k,x.isChecked()) for k,x in H.items()],[("Drehungsausgleich (Lagesensor)",False),("Lagezeiger (Stellung des Tasters)",False),("Ton beim Foto",True)])
H["Lagezeiger (Stellung des Tasters)"].click(); C=D.findChild(o.QComboBox); C.setCurrentIndex(3); C.activated.emit(3); c=o.json.loads((o.DATEN/"einstellungen.json").read_text()); erw("Seite: gespeichert",(c["lage"],c["aus_nach"],C.currentText()),(True,5,"nach 5 Minuten")); H["Lagezeiger (Stellung des Tasters)"].click()
B={x.text():x for x in D.findChildren(o.QPushButton)}; o.QInputDialog.getText=staticmethod(lambda *a,**k:("Labor",True)); B["Kamera benennen …"].click(); LI=D.findChild(o.QListWidget); erw("Seite: benannt",LI.item(0).text(),"Labor  (softish-abc123)")
B["Schließen"].click(); w(50)
# Kamera aus und verbinden
erw("Knopf an",(u.an_aus.text(),u.an_aus.isEnabled()),("Kamera aus",True)); u.an_aus.click(); w(500); fr=u.net.frames; w(700)
erw("getrennt",(u.net.frames==fr,u.an_aus.text(),u.an_aus.isEnabled(),u.area.img,"3 Minuten" in u.lab.text(),u.akku_lab.text()),(True,"Verbinden",True,None,True,"Akku –"))
u.an_aus.click(); w(2200); erw("wieder verbunden",(u.net.frames>fr,u.an_aus.text(),u.an_aus.isEnabled(),u.area.img is not None),(True,"Kamera aus",True,True))
u.net.still.seit-=4*60+45; w(2300); erw("Vorwarnung","gleich getrennt" in u.lab.text(),True); u.foto(); w(2300); erw("Foto hält sie an",(u.net.pause,"Bilder/s" in u.lab.text()),(None,True))
u.net.still.seit-=5*60; w(700); erw("Stillstand trennt",(u.an_aus.text(),"5 Minuten still" in u.lab.text()),("Verbinden",True)); u.combo.setCurrentIndex(0); u.wechseln(0); w(1500); erw("Auswahl verbindet",u.an_aus.text(),"Kamera aus"); u.net.aus_nach=0
o.PAUSE=2; u.an_aus.click(); w(1200); erw("Pause läuft",u.an_aus.text(),"Verbinden"); w(2500); erw("Pause endet von selbst",(u.net.pause,u.an_aus.text(),u.an_aus.isEnabled(),"Bilder/s" in u.lab.text() or "warte" in u.lab.text()),(None,"Kamera aus",True,True))
o.QInputDialog.getText=staticmethod(lambda *a,**k:("Küche",True)); u.kamera_benennen("softish-abc123"); erw("benannt",(u.combo.itemText(1),u.combo.itemData(1)),("Küche","softish-abc123"))
rufe=[]; P0=o.subprocess.Popen; o.subprocess.Popen=lambda a,**k:(rufe.append(a),type("X",(),{"wait":lambda s:0})())[1]; u.foto(); u.ton_schalten(False); u.foto(); erw("Ton nur wenn an",len(rufe),1); o.subprocess.Popen=P0
u.net.aktiv="A"; u.drehen(); u.drehen(); u.net.aktiv="B"; erw("Drehung je Kamera",(u.dreh,u.von("A")["dreh"]),(0,180)); u.net.bekannt+=["A","B"]; u.net.aktiv=None
u.kamera_vergessen("softish-abc123"); erw("vergessen",(u.net.bekannt,u.combo.count()),(["A","B"],3))
o.LOG=o.pathlib.Path(o.DATEN/"l.txt"); [o_log("x"*990) for o_log in [o.log]*0]
sys_out=sys.stdout; sys.stdout=None
for i in range(450): o.log(i,"ü"*500)
sys.stdout=sys_out; z=o.LOG.read_text("utf-8").splitlines(); erw("Protokoll begrenzt",(o.LOG.stat().st_size<=202000,z[-1].split()[1],len(z[0])>500),(True,"449",True))
u.s_akku.emit(15,False); erw("Akku leer rot",(u.akku_lab.text(),"d00000" in u.akku_lab.styleSheet()),("Akku 15 %",True)); u.bild_t=0; u.net.stop.set(); w(300); erw("Akku ohne Kamera",u.akku_lab.text(),"Akku –"); k=n(); u.bild_t=0; u.foto(); erw("altes Bild kein Foto",n(),k)
QTimer.singleShot(0,u.close); t=time.time(); app.exec(); erw("Ende schnell",time.time()-t<3,True)
KAM.wait(30); print("Fehler:", FEHLER or "keine"); sys.exit(bool(FEHLER))
