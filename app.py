import sys, threading, pathlib, subprocess, socket, time, urllib.request, os, html
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QPainter,QPen,QColor,QFont
from PySide6.QtWidgets import *
from core import *
BASE=pathlib.Path(getattr(sys,'_MEIPASS',pathlib.Path(__file__).parent))
class HUD(QWidget):
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.translate(self.width()/2,self.height()/2);s=min(self.width(),self.height())/330;p.scale(s,s)
  for radius,width,color in [(145,2,'#54dce9'),(132,7,'#246b89'),(110,2,'#58dbe9'),(96,4,'#459fb6')]:
   p.setPen(QPen(QColor(color),width));p.drawEllipse(-radius,-radius,2*radius,2*radius)
  for i in range(60):
   p.save();p.rotate(i*6);p.setPen(QPen(QColor('#55b8c9'),1));p.drawLine(0,-140,0,-134);p.restore()
  p.setPen(QPen(QColor('#e6bf48'),3));p.drawArc(-120,-120,240,240,110*16,55*16)
  p.setPen(QColor('#e4fbff'));p.setFont(QFont('Segoe UI',24,QFont.Bold));p.drawText(-140,-25,280,50,Qt.AlignCenter,'J.A.R.V.I.S.')
class Events(QObject):
 chunk=Signal(str);done=Signal(str);status=Signal(str)
class App(QMainWindow):
 def __init__(self):
  super().__init__();self.setWindowTitle('J.A.R.V.I.S. | Genesis');self.resize(1250,760);self.mem=Memory();self.events=Events();self.events.chunk.connect(self.chunk);self.events.done.connect(self.done);self.events.status.connect(self.statusBar().showMessage);self.stop=threading.Event();self.proc=None;self.url=None;self.busy=False
  root=QWidget();self.setCentralWidget(root);layout=QHBoxLayout(root);side=QVBoxLayout();layout.addLayout(side,1);main=QVBoxLayout();layout.addLayout(main,4)
  for title,fn in [('Nova conversa',self.new),('Renomear',self.rename),('Excluir conversa',self.delete),('Instalar motor',self.auto_setup),('Configurar motor manual',self.configure),('Diagnóstico',self.diag),('Memórias',self.facts),('Backup',self.backup)]:
   b=QPushButton(title);b.clicked.connect(fn);side.addWidget(b)
  self.list=QListWidget();side.addWidget(self.list);self.list.currentItemChanged.connect(self.load)
  self.hud=HUD();self.hud.setMinimumHeight(200);main.addWidget(self.hud,2);self.view=QTextBrowser();main.addWidget(self.view,3);self.entry=QPlainTextEdit();self.entry.setPlaceholderText('Como posso auxiliá-lo, Senhor?');self.entry.setMaximumHeight(95);main.addWidget(self.entry)
  row=QHBoxLayout();main.addLayout(row)
  for title,fn in [('Enviar',self.send),('Interromper',self.stop.set),('Ler resposta',self.speak)]:
   b=QPushButton(title);b.clicked.connect(fn);row.addWidget(b)
  main.addWidget(QLabel('NEXORIUM INDUSTRIES · V1.0'));self.refresh();self.statusBar().showMessage('Instale o motor local para iniciar.');self.restore_engine()
 def refresh(self):
  self.list.clear()
  for i,t in self.mem.chats():
   item=QListWidgetItem(t);item.setData(Qt.UserRole,i);self.list.addItem(item)
  if self.list.count():self.list.setCurrentRow(0)
  else:self.new()
 def new(self):
  if self.busy:return
  self.mem.new();self.refresh()
 def load(self,item,old=None):
  if not item:return
  if self.busy:return
  self.cid=item.data(Qt.UserRole);self.render()
 def render(self):
  self.view.setPlainText('\n\n'.join(('Senhor' if m['role']=='user' else 'J.A.R.V.I.S.')+':\n'+m['content'] for m in self.mem.history(self.cid)))
 def rename(self):
  if self.busy:return
  t,ok=QInputDialog.getText(self,'Conversa','Novo título');
  if ok and t.strip():self.mem.rename(self.cid,t);self.refresh()
 def delete(self):
  if not self.busy and QMessageBox.question(self,'Excluir','Excluir esta conversa?')==QMessageBox.Yes:self.mem.delete(self.cid);self.refresh()
 def diag(self):
  try:QMessageBox.information(self,'SENTINELA',json.dumps(hardware(),ensure_ascii=False,indent=2))
  except Exception as e:QMessageBox.warning(self,'Diagnóstico',str(e))
 def facts(self):
  if self.busy:return
  d=QDialog(self);d.setWindowTitle('Memórias locais');l=QVBoxLayout(d);w=QListWidget();l.addWidget(w)
  def reload():
   w.clear()
   for i,t in self.mem.facts():
    it=QListWidgetItem(t);it.setData(Qt.UserRole,i);w.addItem(it)
  def add():
   t,ok=QInputDialog.getText(d,'Memória','Informação');
   if ok and t.strip():self.mem.save_fact(t);reload()
  def delete():
   if w.currentItem():self.mem.delete_fact(w.currentItem().data(Qt.UserRole));reload()
  for t,f in [('Adicionar',add),('Excluir selecionada',delete)]:
   b=QPushButton(t);b.clicked.connect(f);l.addWidget(b)
  reload();d.exec()
 def backup(self):
  p,_=QFileDialog.getSaveFileName(self,'Backup','','SQLite (*.db)');
  if p:
   try:self.mem.backup(p);QMessageBox.information(self,'ULTRON','Backup verificado.')
   except Exception as e:QMessageBox.warning(self,'ULTRON',str(e))
 def configure(self):
  if self.busy:return
  exe,_=QFileDialog.getOpenFileName(self,'Selecione llama-server.exe');
  if not exe:return
  model,_=QFileDialog.getOpenFileName(self,'Selecione modelo GGUF','','GGUF (*.gguf)');
  if not model:return
  try:
   h=hardware();cfg=profile(h);size=pathlib.Path(model).stat().st_size/2**30
   if size+3>h['available']:raise RuntimeError('Memória disponível insuficiente para margem de segurança.')
   self.start_engine(exe,model,cfg)
  except Exception as e:QMessageBox.warning(self,'Motor',str(e))
 def auto_setup(self):
  if self.busy:return
  from setup_gui import Setup
  d=Setup(self)
  if d.exec() and d.result_data:
   try:self.start_engine(**d.result_data)
   except Exception as e:QMessageBox.warning(self,'Motor',str(e))
 def restore_engine(self):
  p=ROOT/'engine.json'
  if p.exists():
   try:self.start_engine(**json.loads(p.read_text(encoding='utf-8')))
   except Exception as e:self.statusBar().showMessage(str(e))
 def start_engine(self,exe,model,cfg):
  if pathlib.Path(model).stat().st_size/2**30+3>hardware()['available']:raise RuntimeError('RAM disponível insuficiente.')
  if self.proc:
   self.proc.terminate()
   try:self.proc.wait(timeout=3)
   except subprocess.TimeoutExpired:self.proc.kill()
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  self.url=None
  self.proc=subprocess.Popen([exe,'-m',model,'--host','127.0.0.1','--port',str(port),'-c',str(cfg['context']),'-t',str(cfg['threads']),'-ngl','0'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000 if os.name=='nt' else 0)
  self.url=f'http://127.0.0.1:{port}';self.statusBar().showMessage('Carregando modelo local…')
 def send(self):
  if self.busy:return
  if not self.url:QMessageBox.warning(self,'Motor','Configure o motor local primeiro.');return
  t=self.entry.toPlainText().strip()
  if not t:return
  self.entry.clear();self.mem.add(self.cid,'user',t);self.render();self.view.append('\nJ.A.R.V.I.S.:');self.busy=True;self.list.setEnabled(False);self.stop.clear();self.answer='';url=self.url
  words=set(t.lower().split());facts=[f for _,f in self.mem.facts() if words.intersection(f.lower().split())][:5];prompt=(BASE/'personality.txt').read_text(encoding='utf-8')+'\nMemórias relevantes: '+str(facts);msgs=[dict(role='system',content=prompt)]+self.mem.history(self.cid,8)
  def run():
   try:
    for _ in range(120):
     if self.stop.is_set():raise InterruptedError('Cancelado')
     if self.proc.poll() is not None:raise RuntimeError('Motor encerrou durante inicialização.')
     try:
      with urllib.request.urlopen(url+'/health',timeout=2) as r:
       if r.status==200:break
     except OSError:time.sleep(1)
    else:raise TimeoutError('Motor não ficou pronto.')
    for part in stream(url,msgs,self.stop):self.events.chunk.emit(part)
    self.events.done.emit('')
   except Exception as e:self.events.done.emit(str(e))
  threading.Thread(target=run,daemon=True).start()
 def chunk(self,t):
  self.answer+=t;self.view.moveCursor(self.view.textCursor().MoveOperation.End);self.view.insertPlainText(t);self.view.ensureCursorVisible()
 def done(self,error):
  if self.answer:self.mem.add(self.cid,'assistant',self.answer)
  self.busy=False;self.list.setEnabled(True);self.render();self.statusBar().showMessage(error or 'Pronto')
 def speak(self):
  if os.name!='nt':return
  t=next((m['content'] for m in reversed(self.mem.history(self.cid)) if m['role']=='assistant'),'')
  if t:
   env=os.environ.copy();env['JARVIS_SPEECH']=t[:12000];subprocess.Popen(['powershell','-NoProfile','-Command','Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak($env:JARVIS_SPEECH)'],env=env,creationflags=0x08000000)
 def closeEvent(self,e):
  self.stop.set()
  if self.proc:self.proc.terminate()
  e.accept()
if __name__=='__main__':
 app=QApplication(sys.argv);app.setStyleSheet('QWidget{background:#081820;color:#ccebf1;font:14px Segoe UI} QPushButton,QPlainTextEdit,QTextBrowser,QListWidget{background:#102a36;border:1px solid #28576a;border-radius:6px;padding:8px} QPushButton:hover{background:#1a4354}');w=App();w.showMaximized();sys.exit(app.exec())
