from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QDoubleSpinBox, QComboBox
from pynput import keyboard, mouse
from src.logic.autoclicker import AutoClicker
from src.view.windowMessages import MensajesWindow
from src.view.mainWindow import Ui_MainWindow
from src.view.dialogDetectarTecla import Ui_dialogDetectarTecla
from PyQt6.QtCore import QThread, pyqtSignal, QSettings, QObject, QEvent
from src.logic.clickeableLabel import ClickableLabel


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.autoclickerDetectado = None
        self.autoclickerDetectado_name = ""
        self.boton_a_repetir = None
        self.last_double_spin_box_value = None
        self.last_combo_box_value = None
        self.mainWindow = Ui_MainWindow()
        self.mainWindow.setupUi(self)
        self.detectarTeclaWindow = DialogWindowDetectarTecla(self)
        self.reduction_percentage = None
        self.toggleElement_text = None
        self.click_interval1 = None
        self.autoclicker1 = None
        self.autoclicker2 = None
        self.listaComboBox = []
        self.initGUI()
        self.autoclicker_state1 = False
        self.autoclicker_state2 = False

        # Recepcionar señales emitidas desde la clase
        self.event_listener_thread = EventListenerThread()
        self.event_listener_thread.tecla_detectada.connect(self.on_tecla_detectada)
        self.event_listener_thread.click_detectado.connect(self.on_click_detectado)
        self.event_listener_thread.start()
        self.event_listener_thread.finished.connect(self.on_thread_finished)

        self.dialogWindow_open = False
        self.settings = QSettings("JosueELPAPI", "AutoclickerOriginal")
        self.cargar_configuraciones()

    def cargar_configuraciones(self):
        # Cargar valores previamente grabados
        last_combo_box_value = self.settings.value("last_combo_box_value")
        last_double_spin_box_value = self.settings.value("last_double_spin_box_value")

        # Configurar el ComboBox con el valor cargado
        if last_combo_box_value is not None:
            index = self.mainWindow.comboBoxKey.findText(str(last_combo_box_value))
            if index != -1:
                self.mainWindow.comboBoxKey.setCurrentIndex(index)
            else:
                self.agregarTeclaDetectadaComboBox(last_combo_box_value, self.mainWindow.comboBoxKey)

        # Configurar el DoubleSpinBox con el valor cargado
        if last_double_spin_box_value is not None:
            self.mainWindow.doubleSpinBoxInterval.setValue(float(last_double_spin_box_value))

        # Imprimir mensajes de depuración
        print(f"Cargando configuraciones: last_combo_box_value={last_combo_box_value}, "
              f"last_double_spin_box_value={last_double_spin_box_value}\n")

    def guardar_configuraciones(self):
        # Guardar el último valor seleccionado del ComboBox
        self.last_combo_box_value = self.mainWindow.comboBoxKey.currentText()
        self.settings.setValue("last_combo_box_value", self.last_combo_box_value)

        # Guardar el último valor del DoubleSpinBox
        self.last_double_spin_box_value = self.mainWindow.doubleSpinBoxInterval.value()
        self.settings.setValue("last_double_spin_box_value", float(self.last_double_spin_box_value))

        print(f"Guardando configuraciones: tecla_activacion = {self.last_combo_box_value}, "
              f"click_interval = {self.last_double_spin_box_value}\n")

    def on_tecla_detectada(self, tecla):
        try:
            if not self.dialogWindow_open:
                tecla = tecla.upper()
                self.reduction_percentage = 0.8

                finded = False
                for comboBox in self.listaComboBox:
                    # Verificar si la tecla presionada es igual a la que se muestra en algún comboBox
                    if comboBox.currentText() == tecla:
                        finded = True
                        if comboBox == self.mainWindow.comboBoxKey:
                            print(f"Se presionó la tecla de activación/pausa: {tecla}")
                            if self.autoclicker_state1:
                                self.pausar(self.mainWindow.groupBox1)
                            else:
                                self.empezar(self.mainWindow.groupBox1)
                        elif comboBox == self.mainWindow.comboBoxKey_2:
                            print(f"Se presionó la tecla de activación/pausa 2: {tecla}")
                            if self.autoclicker_state2:
                                self.pausar(self.mainWindow.groupBox2)
                            else:
                                self.empezar(self.mainWindow.groupBox2)
                        break

                if not finded:
                    print("\nTecla de activación/pausa no encontrada en la lista")

                print("\nAutoclicker_state1: ", self.autoclicker_state1)
                print("Autoclicker_state2: ", self.autoclicker_state2)
                print()
        except Exception as e:
            print("Excepción ocurrida en on_tecla_detectada", e)

    def on_click_detectado(self, button):
        try:
            if not self.dialogWindow_open:
                if not button == "Button.left" and not button == "Button.right":
                    self.reduction_percentage = 0.9

                    finded = False
                    for comboBox in self.listaComboBox:
                        if comboBox.currentText() == button:
                            finded = True
                            if comboBox == self.mainWindow.comboBoxKey:
                                if self.autoclicker_state1:  # Verificar si el autoclicker1 está activo
                                    print(f"\nSe presionó de nuevo el botón de pausa para autoclicker 1: {button}")
                                    self.pausar(self.mainWindow.groupBox1)
                                else:
                                    print(f"\nSe presionó  el botón de activación para autoclicker 1: {button}")
                                    self.empezar(self.mainWindow.groupBox1)
                            elif comboBox == self.mainWindow.comboBoxKey_2:
                                if self.autoclicker_state2:
                                    print(f"\nSe presionó de nuevo el botón de pausa para "
                                          f"autoclicker 2: {button}")
                                    self.pausar(self.mainWindow.groupBox2)
                                else:
                                    print(f"\nSe presionó  el botón de activación para "
                                          f"autoclicker 2: {button}")
                                    self.empezar(self.mainWindow.groupBox2)
                            break

                    if not finded:
                        print("\nBotón de activación/pausa no encontrado en la lista")

                    print("\nAutoclicker_state1: ", self.autoclicker_state1)
                    print("Autoclicker_state2: ", self.autoclicker_state2)
                    print()
        except Exception as e:
            print("Excepción ocurrida en on_click_detectado", e)

    def mostrar(self):
        self.show()

    def closeEvent(self, event):
        try:
            print("CLOSE EVENT MAIN WINDOW")
            self.event_listener_thread.terminate_thread()
            self.guardar_configuraciones()
            self.pausar(self.mainWindow.groupBox1)  # Pausa el autoclicker antes de cerrar la ventana
            self.pausar(self.mainWindow.groupBox2)
        except Exception as e:
            print("Error al detener listeners o pausar autoclicker antes de cerrar la ventana:", e)
        finally:
            self.close()

    def irInicio(self):
        self.mainWindow.stackedWidget.setCurrentIndex(1)

    def irAcercaDe(self):
        self.mainWindow.stackedWidget.setCurrentIndex(0)

    def pausar_listener_mainWindow(self):
        self.event_listener_thread.pausar_listener("MAIN")

    def reactivar_listener_mainWindow(self):
        self.event_listener_thread.reactivar_listener("MAIN")

    def mostrarVentanaAuxiliar(self, numBotonDetectarTecla):
        if not self.autoclicker_state1 and not self.autoclicker_state2:
            self.dialogWindow_open = True
            self.pausar_listener_mainWindow()
            self.detectarTeclaWindow.mostrar(numBotonDetectarTecla)

    def obtenerTeclaClickDetectado(self, detected_element, numBotonDetectarTecla):
        try:
            self.dialogWindow_open = False

            if numBotonDetectarTecla == 0:
                comboBoxAuxiliar = self.mainWindow.comboBoxKey
            elif numBotonDetectarTecla == 1:
                comboBoxAuxiliar = self.mainWindow.comboBoxKey_2

            if detected_element == "Button.left" or detected_element == "Button.right":
                mensaje = f"No se permite a {detected_element} como tecla de activación."
                print(mensaje)
                MensajesWindow.mostrarMensajeAdvertencia(mensaje)
            else:
                finded = False
                for comboBox in self.listaComboBox:
                    if comboBox.findText(detected_element) != -1:
                        finded = True
                        mensaje = f"El elemento {detected_element} ya se encuentra registrado en una lista."
                        print(mensaje)
                        MensajesWindow.mostrarMensajeElementoDuplicado(mensaje)
                        break
                if not finded:
                    self.agregarTeclaDetectadaComboBox(detected_element, comboBoxAuxiliar)

            self.reactivar_listener_mainWindow()
        except Exception as e:
            print("Error inesperado durante la obtención de la tecla/click detectado", e)

    def agregarTeclaDetectadaComboBox(self, detected_element, combo_box):
        combo_box.addItem(str(detected_element))
        last_index = combo_box.count() - 1
        combo_box.setCurrentIndex(last_index)

    def empezar(self, groupBoxDetectado):
        try:
            if groupBoxDetectado.objectName() == "groupBox1":
                if not self.autoclicker1:  # Si no existe el objeto autoclicker aún, entonces se crea el objeto
                    self.autoclicker1 = AutoClicker()
                self.autoclickerDetectado = self.autoclicker1
                self.autoclickerDetectado_name = "Autoclicker 1"
                # Acceder a los elementos dentro del groupBoxDetectado
                click_interval = groupBoxDetectado.findChild(QDoubleSpinBox, "doubleSpinBoxInterval").value()
                toggleElement_text = groupBoxDetectado.findChild(QComboBox, "comboBoxKey").currentText()
                boton_a_repetir = groupBoxDetectado.findChild(QComboBox, "comboBoxRepeatKey").currentText()
            elif groupBoxDetectado.objectName() == "groupBox2":
                if not self.autoclicker2:
                    self.autoclicker2 = AutoClicker()
                self.autoclickerDetectado = self.autoclicker2
                self.autoclickerDetectado_name = "Autoclicker 2"
                click_interval = groupBoxDetectado.findChild(QDoubleSpinBox, "doubleSpinBoxInterval_2").value()
                toggleElement_text = groupBoxDetectado.findChild(QComboBox, "comboBoxKey_2").currentText()
                boton_a_repetir = groupBoxDetectado.findChild(QComboBox, "comboBoxRepeatKey_2").currentText()

            if click_interval <= 0:
                mensaje = "Seleccione un intervalo de click mayor a 0"
                print(mensaje)
                MensajesWindow.mostrarMensajeAdvertencia(mensaje)
            else:
                self.autoclickerDetectado.actualizarDatos(self.autoclickerDetectado_name, click_interval, toggleElement_text,
                                                          self.reduction_percentage, boton_a_repetir)

                self.autoclickerDetectado.iniciarHilo()
                print(self.autoclickerDetectado)
                if groupBoxDetectado.objectName() == "groupBox1":
                    self.autoclicker_state1 = True
                elif groupBoxDetectado.objectName() == "groupBox2":
                    self.autoclicker_state2 = True

                print("\n========= EMPEZAR", self.autoclickerDetectado_name, "=========")
                print(f"Intervalo de click: {click_interval}")
                print(f"Elemento de activación: {toggleElement_text}")
                print(f"Porcentaje de reducción: {self.reduction_percentage}")
                print(f"Botón a repetir: {boton_a_repetir}")
        except Exception as e:
            print("Error inesperado durante la ejecución del autoclicker: ", e)

    def pausar(self, groupBoxDetectado):
        try:
            print("\nPausando el autoclicker de", groupBoxDetectado.objectName())
            if groupBoxDetectado.objectName() == "groupBox1":
                if self.autoclicker_state1:
                    self.autoclicker1.pausarHilo()
                    self.autoclicker_state1 = False
            elif groupBoxDetectado.objectName() == "groupBox2":
                if self.autoclicker_state2:
                    self.autoclicker2.pausarHilo()
                    self.autoclicker_state2 = False
        except Exception as e:
            print("Error inesperado durante la pausa del autoclicker: ", e)

    def clickLabel(self, labelName):
        print(f"Hiciste click en el label: {labelName}")
        if self.autoclicker_state1 or self.autoclicker_state2:
            print("Debes apagar los autoclickers para poder agregar más autoclickers")
        else:
            print("Autoclickers apagados...")
            self.agregarAutoclicker()

    def agregarAutoclicker(self):
        print("Agregando autoclicker")

    def initGUI(self):
        try:
            # agregar elementos a la lista de Combobox
            self.listaComboBox.append(self.mainWindow.comboBoxKey)
            self.listaComboBox.append(self.mainWindow.comboBoxKey_2)

            comboBox_names = [comboBox.objectName() for comboBox in self.listaComboBox]

            print("ComboBox agregados a la lista: ", comboBox_names)

            self.mainWindow.stackedWidget.setCurrentIndex(1)

            # menubar
            self.mainWindow.actionInicio.triggered.connect(self.irInicio)
            self.mainWindow.actionAcercaDe.triggered.connect(self.irAcercaDe)

            # botones
            self.mainWindow.pushButtonAgregarAutoclicker.clicked.connect(self.agregarAutoclicker)
            self.mainWindow.labelAgregarAutoclicker.clicked.connect(self.clickLabel)
            self.mainWindow.pushButtonDetectarTeclaActivacion.clicked.connect(lambda: self.mostrarVentanaAuxiliar(0))
            self.mainWindow.pushButtonDetectarTeclaActivacion2.clicked.connect(lambda: self.mostrarVentanaAuxiliar(1))
            self.mainWindow.pushButtonEmpezar.clicked.connect(self.empezar)
            self.mainWindow.pushButtonPausar.clicked.connect(self.pausar)
        except Exception as e:
            print(e)

    def on_thread_finished(self):
        print("El hilo ha finalizado.\n")


class DialogWindowDetectarTecla(QtWidgets.QDialog):
    def __init__(self, parent=None):
        try:
            super().__init__(parent)
            self.numBotonDetectarTecla = None
            self.detectarTeclaWindow = Ui_dialogDetectarTecla()
            self.detectarTeclaWindow.setupUi(self)
            self.parent = parent
            self.event_listener_thread2 = EventListenerThread()
            self.event_listener_thread2.tecla_detectada.connect(self.on_tecla_detectada)
            self.event_listener_thread2.click_detectado.connect(self.on_click_detectado)
            self.event_listener_thread2.start()
            self.event_listener_thread2.pausar_listener("DIALOG")

        except Exception as e:
            print(e)

    def mostrar(self, numBotonDetectarTecla):
        self.event_listener_thread2.reactivar_listener("DIALOG")
        self.numBotonDetectarTecla = numBotonDetectarTecla
        self.show()

    def closeEvent(self, event):
        self.event_listener_thread2.pausar_listener("DIALOG")
        self.close()

    def on_tecla_detectada(self, tecla):
        try:
            tecla = tecla.upper()
            #print(f"\nTecla detectada en dialog: {tecla}")
            self.event_listener_thread2.pausar_listener("DIALOG")
            self.parent.obtenerTeclaClickDetectado(tecla, self.numBotonDetectarTecla)
            self.close()
        except Exception as e:
            print(e)

    def on_click_detectado(self, button):
        try:
            #print(f"\nBotón de mouse detectado en dialog: {button}")
            self.event_listener_thread2.pausar_listener("DIALOG")
            self.parent.obtenerTeclaClickDetectado(button, self.numBotonDetectarTecla)
            self.close()
        except Exception as e:
            print(e)


class EventListenerThread(QThread):
    tecla_detectada = pyqtSignal(str)
    click_detectado = pyqtSignal(str)

    def __init__(self):
        super(EventListenerThread, self).__init__()
        self.keyboard_listener = None
        self.mouse_listener = None
        self.pressed_keys = set()
        self.pressed_buttons = set()
        self.pause_requested = False

    def run(self):
        self.keyboard_listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.mouse_listener = mouse.Listener(on_click=self.on_click)

        self.keyboard_listener.start()
        self.mouse_listener.start()

    def on_press(self, key):
        try:
            if self.pause_requested:
                return

            if hasattr(key, 'char'):
                tecla = key.char
            else:
                tecla = str(key)

            self.tecla_detectada.emit(tecla)
            self.pressed_keys.add(tecla)
        except Exception as e:
            print(f"Error en on_press: {e}")

    def on_release(self, key):
        try:
            #if self.pause_requested:
            #    return

            if hasattr(key, 'char'):
                tecla = key.char
            else:
                tecla = str(key)
            self.pressed_keys.discard(tecla)
            # print("Releasing: ", tecla)
        except Exception as e:
            print(f"Error en on_release: {e}")

    def on_click(self, x, y, button, pressed):
        try:
            if self.pause_requested:
                return

            button_str = str(button)

            if pressed:
                #if button_str not in self.pressed_buttons:
                self.click_detectado.emit(button_str)
                   # self.pressed_buttons.add(button_str)
            #else:
            #    self.pressed_buttons.discard(button_str)
            #print(self.pressed_buttons)
        except Exception as e:
            print(f"Error en on_click: {e}")

    def pausar_listener(self, window):
        self.pause_requested = True
        print("\nSe pausaron los listeners desde", window)

    def reactivar_listener(self, window):
        self.pause_requested = False
        print("\nSe reactivaron los listeners desde", window)

    def terminate_thread(self):
        try:
            self.keyboard_listener.stop()
            self.mouse_listener.stop()
            self.finished.emit()
        except Exception as e:
            print(f"Error al detener el hilo: {e}")
