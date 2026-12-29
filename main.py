from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon
from PyQt5.uic import loadUi
from qdarktheme import setup_theme
from sys import argv, exit
from qrcode import QRCode
from models.notify import Notify
from models.version import Version
from os import system, getenv
from functools import cache
from datetime import datetime as dt
from webbrowser import open_new_tab

try:
    import keyring
except Exception:
    keyring = None

qr = QRCode()
app = QApplication(argv)
APP_NAME = "Desktop_GQR"

def _kr_get(name):
    if not keyring:
        return None
    try:
        return keyring.get_password(APP_NAME, name)
    except Exception:
        return None

def _kr_set(name, value):
    if not keyring or not value:
        return
    try:
        keyring.set_password(APP_NAME, name, value)
    except Exception:
        pass

def _kr_del(name):
    if not keyring:
        return
    try:
        keyring.delete_password(APP_NAME, name)
    except Exception:
        pass

class GQR:
    def __init__(self):
        setup_theme('dark')
        self.win = loadUi('src/ui/main.ui')
        self.callbacks()
        self.confirmar_dados()
        self.win.pages.setCurrentWidget(self.win.login)
        self.win.nivel.setCurrentText('3 - CR')
        self.pg = self.win.pg
        self.win.fmPg.hide()
        version = Version().get_version()
        self.win.credits.setText(f'Desenvolvido por tecnobreve 2024 ? - Vers?o: {version}')
        self.win.show()
        exit(app.exec_())
    
    def msg(self, msg):
        QMessageBox.about(self.win, 'Gerador QR', msg)

    def callbacks(self):
        # self.win.btnLogin.clicked.connect(lambda: Thread(target=self.connect).start())
        self.win.btnLogin.clicked.connect(self.connect)
        self.win.btnGerar.clicked.connect(self.gerar)
        self.win.btnPasta.clicked.connect(self.abrir_pasta)

        self.win.btnGit.clicked.connect(self.abrir_github)
        self.win.btnYt.clicked.connect(self.abrir_youtube)
        self.win.btnDocs.clicked.connect(self.abrir_docs)
        self.win.btnTelegram.clicked.connect(self.abrir_telegram)

    def add_value(self, x):
        self.pg.setValue(x)

    # Functions
    def confirmar_dados(self):
        """Carrega credenciais do keyring/env (nunca de arquivo local)."""
        user = self.win.user.text() or getenv('DB_UID') or _kr_get('user') or ''
        pwd = self.win.pwd.text() or getenv('DB_PWD') or _kr_get('pwd') or ''
        server = self.win.server.text() or getenv('DB_SERVER') or _kr_get('server') or ''
        if user: self.win.user.setText(user)
        if pwd: self.win.pwd.setText(pwd)
        if server: self.win.server.setText(server)
        if user or pwd or server:
            self.win.salvar.setChecked(bool(_kr_get('user') or _kr_get('server')))

    def salvar_credenciais(self):
        user = self.win.user.text().strip()
        pwd = self.win.pwd.text()
        server = self.win.server.text().strip()
        if self.win.salvar.isChecked():
            _kr_set('user', user); _kr_set('pwd', pwd); _kr_set('server', server)
        else:
            _kr_del('user'); _kr_del('pwd'); _kr_del('server')

    def connect(self):
        user = self.win.user.text().strip()
        pwd = self.win.pwd.text()
        server = self.win.server.text().strip()

        self.win.fmPg.show()
        self.add_value(0)
        self.salvar_credenciais()

        self.add_value(10)
        res = qr.new_connect_db(user, pwd, server)
        print(res)
        if res == 'Conectado':
            self.add_value(20)
            self.crs()
            self.win.fmPg.hide()
            self.win.cr.currentTextChanged.connect(lambda x: self.mudar_template(x))
            self.win.username.setText(user)
            self.win.dateuser.setText(dt.now().strftime('Login: %d/%m/%Y %H:%M'))
            self.win.pages.setCurrentWidget(self.win.main)
        else: 
            self.win.fmPg.hide()
            self.msg(res)

    def abrir_pasta(self):
        system("CD QRCodes && explorer .")

    def crs(self):
        crs = qr.cons_crs()
        self.add_value(30)

        self.win.cr.clear()
        for i in crs:
            self.win.cr.addItem(i)
        self.add_value(40)
    
    @cache
    def mudar_template(self, cr):
        if ' - POR - ' in cr: tmp = 'src/cores/modeloAzulEscuro.png'
        elif ' - MAV - ' in cr: tmp = 'src/cores/modeloVerde.png'
        elif ' - MAP -' in cr: tmp = 'src/cores/modeloVermelho.png'
        elif ' - LPG -' in cr: tmp = 'src/cores/modeloAzul.png'
        elif ' - SEG -' in cr: tmp = 'src/cores/modeloAzulEscuro.png'
        else: tmp = 'src/cores/modeloCinza.png'
        self.win.qr.setIcon(QIcon(tmp))

    def gerar(self):
        self.win.fmPg.show()
        self.add_value(10)
        cr = self.win.cr.currentText()
        self.add_value(20)
        op_nivel = self.win.op_nivel.currentText()
        self.add_value(30)
        nivel = self.win.nivel.currentText()
        self.add_value(40)
        empresa = self.win.empresa.currentText()
        self.add_value(50)
        tipo = self.win.tipo.currentText()
        self.add_value(60)
        print(cr, '=', nivel, op_nivel, empresa, tipo)
        res = qr.gerar(cr, '=', nivel, op_nivel, empresa, tipo)
        Notify()
        self.add_value(100)
        self.msg(res)
        self.win.fmPg.hide()   

    def abrir_youtube(self):
        open_new_tab('https://www.youtube.com/watch?v=W6hMMplTn0Q&t=15s')

    def abrir_telegram(self):
        open_new_tab('https://t.me/gps_cns_bot')

    def abrir_docs(self):
        open_new_tab('https://desktop-gqr.readthedocs.io/en/latest/#como-gerar')

    def abrir_github(self):
        open_new_tab('https://github.com/foxtec198/Desktop_GQR')

GQR()