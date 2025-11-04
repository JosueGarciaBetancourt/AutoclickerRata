from PyQt6 import QtWidgets, QtCore, QtGui
from src.view.windowMessages import MensajesWindow


class AutoclickerWidget(QtWidgets.QGroupBox):
    def __init__(self, numAutoclicker, page1StackedWidget, parent=None):
        if numAutoclicker <= 2:
            mensaje = "No es posible crear autoclicker 1 ó 2, este ya existe"
            MensajesWindow.mostrarMensajeElementoDuplicado(mensaje)
            raise ValueError(mensaje)

        super().__init__(parent)
        self.setupUi()
        self.numAutoclicker = numAutoclicker
        self.page1StackedWidget = page1StackedWidget

    def setupUi(self):
        _translate = QtCore.QCoreApplication.translate

        # Widgets que constituyen un autoclicker

        # groupBox
        self.groupBox = QtWidgets.QGroupBox(parent=self.page1StackedWidget)
        self.groupBox.setGeometry(QtCore.QRect(0, self.groupBoxAnterior_y + 210, 391, 211))  # x, y, ancho, alto
        self.groupBox.setAutoFillBackground(False)
        self.groupBox.setStyleSheet("QGroupBox { border: 0; }\n")
        self.groupBox.setTitle("")
        self.groupBox.setObjectName(f"groupBox{self.numAutoclicker}")

        #  lblIntervalo
        font = QtGui.QFont()
        font.setPointSize(10)
        font.setBold(True)
        self.lblIntervalo.setFont(font)
        self.lblIntervalo.setStyleSheet("color: #efeaff;\nfont-weight: 525;")
        self.lblIntervalo.setObjectName(f"labelIntervalo{self.numAutoclicker}")

        # doubleSpinBoxInterval
        self.doubleSpinBoxInterval = QtWidgets.QDoubleSpinBox(parent=self.groupBox)
        self.doubleSpinBoxInterval.setGeometry(QtCore.QRect(263, 50, 62, 22))
        self.doubleSpinBoxInterval.setStyleSheet("font: 10pt \"Segoe UI\";\n"
                                                 "background-color: #f9f5fe;")
        self.doubleSpinBoxInterval.setButtonSymbols(QtWidgets.QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.doubleSpinBoxInterval.setAccelerated(False)
        self.doubleSpinBoxInterval.setProperty("showGroupSeparator", False)
        self.doubleSpinBoxInterval.setDecimals(3)
        self.doubleSpinBoxInterval.setMaximum(10.0)
        self.doubleSpinBoxInterval.setSingleStep(1.0)
        self.doubleSpinBoxInterval.setStepType(QtWidgets.QAbstractSpinBox.StepType.AdaptiveDecimalStepType)
        self.doubleSpinBoxInterval.setProperty("value", 0.03)
        self.doubleSpinBoxInterval.setObjectName("doubleSpinBoxInterval")