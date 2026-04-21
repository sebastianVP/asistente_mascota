import sys
from PyQt5 import QtWidgets, QtGui, QtCore
#from brain import generar_respuesta
#from memory import guardar_interaccion

import os

print(os.path.exists("assets/asistente_P006.gif"))

class Mascota(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Ventana sin bordes y siempre encima
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint
        )

        # Fondo transparente
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)

        # Tamaño de la ventana
        self.setFixedSize(220, 260)

        layout = QtWidgets.QVBoxLayout()

        # 🐸 Label del personaje
        self.label = QtWidgets.QLabel()

        path = "assets/asistente_P006.gif"
        print("GIF existe:", os.path.exists(path))

        self.movie = QtGui.QMovie(path)

        # 🔥 CONTROL DE TAMAÑO (CLAVE)
        self.label.setFixedSize(200, 200)
        self.label.setScaledContents(True)
        self.movie.setScaledSize(QtCore.QSize(200, 200))

        self.label.setMovie(self.movie)
        self.movie.start()

        # Input de texto
        self.input = QtWidgets.QLineEdit()
        self.input.setPlaceholderText("Habla conmigo...")
        self.input.returnPressed.connect(self.procesar)

        # Output
        self.output = QtWidgets.QLabel("")
        self.output.setWordWrap(True)

        layout.addWidget(self.label)
        layout.addWidget(self.input)
        layout.addWidget(self.output)

        self.setLayout(layout)
        # Variables para mover la ventana
        self.offset = None

    # 🖱️ Permitir arrastrar la mascota
    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.offset is not None:
            self.move(self.pos() + event.pos() - self.offset)

    def mouseReleaseEvent(self, event):
        self.offset = None

    def procesar(self):
        user_text = self.input.text()

        #respuesta = generar_respuesta(user_text)
        respuesta = "Hola 👋 soy tu asistente"
        #guardar_interaccion(user_text, respuesta)

        self.output.setText(respuesta)
        self.input.clear()

# Ejecutar app
app = QtWidgets.QApplication(sys.argv)
mascota = Mascota()
mascota.show()
sys.exit(app.exec_())