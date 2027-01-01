from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QProgressBar,QComboBox,QMessageBox
from PySide6.QtCore import QObject,Signal
import threading
import setup_engine
class Events(QObject):
    planned=Signal(object,object); progress=Signal(str,int); failed=Signal(str); ready=Signal(object)
class Setup(QDialog):
    def __init__(self,parent):
        super().__init__(parent);self.setWindowTitle('J.A.R.V.I.S. | Preparação do motor');self.resize(620,280);self.stop=threading.Event();self.result_data=None;self.active=False
        l=QVBoxLayout(self);l.addWidget(QLabel('NEXORIUM INDUSTRIES · GENESIS'));self.label=QLabel('Selecione um perfil. A consulta de metadados usa GitHub e Hugging Face.');self.label.setWordWrap(True);l.addWidget(self.label)
        self.mode=QComboBox();self.mode.addItems(['Automático','Econômico']);l.addWidget(self.mode);self.bar=QProgressBar();l.addWidget(self.bar)
        self.go=QPushButton('Consultar componentes');l.addWidget(self.go);self.go.clicked.connect(self.plan)
        cancel=QPushButton('Cancelar');l.addWidget(cancel);cancel.clicked.connect(self.cancel)
        self.events=Events();self.events.planned.connect(self.confirm);self.events.progress.connect(self.update_progress);self.events.failed.connect(self.fail);self.events.ready.connect(self.ready)
    def worker(self,fn):
        self.active=True;self.go.setEnabled(False)
        def run():
            try:fn()
            except Exception as e:self.events.failed.emit(str(e))
        threading.Thread(target=run,daemon=True).start()
    def plan(self):
        self.stop.clear();mode='eco' if self.mode.currentIndex() else 'auto';self.bar.setRange(0,0);self.label.setText('Consultando hardware e metadados oficiais…');self.worker(lambda:self.events.planned.emit(*setup_engine.plan(mode)))
    def confirm(self,files,cfg):
        self.active=False;self.bar.setRange(0,100)
        if self.stop.is_set():self.reject();return
        msg='\n'.join(f"{f['name']}: {f['size']/2**30:.2f} GiB" for f in files)
        if QMessageBox.question(self,'Autorizar downloads',msg+'\nBaixar e verificar estes componentes?')!=QMessageBox.Yes:self.go.setEnabled(True);return
        self.worker(lambda:self.events.ready.emit(setup_engine.install(files,cfg,self.stop,lambda n,a,b:self.events.progress.emit(n,int(a*100/b)))))
    def update_progress(self,n,p):self.label.setText(n+' — progresso do arquivo atual');self.bar.setValue(p)
    def fail(self,e):self.active=False;self.bar.setRange(0,100);self.label.setText(e);self.go.setEnabled(True)
    def ready(self,data):self.active=False;self.result_data=data;self.accept()
    def cancel(self):
        self.stop.set()
        if not self.active:self.reject()
        else:self.label.setText('Cancelamento solicitado; aguardando operação atual.')
    def closeEvent(self,e):
        if self.active:self.cancel();e.ignore()
        else:e.accept()
