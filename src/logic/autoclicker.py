import time
import threading
from PyQt6.QtCore import QObject
from pynput import mouse, keyboard


class AutoClicker(QObject):

    def __init__(self):
        super(AutoClicker, self).__init__()
        self.autoclickerDetectado_name = None
        self.next_click_time = None
        self.click_thread = None
        self.clicking = False
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        self.activation_input = None  # Button.middle | H | Y | Button.right | etc
        self.click_interval = 0.05
        self.stop_click_thread = threading.Event()
        self.resume_click_thread = threading.Event()  # Evento para reanudar el hilo
        self.resume_click_thread.set()  # Inicialmente, el hilo está listo para reanudarse
        self.reduction_percentage = None
        self.boton_repetir = None

    def actualizarDatos(self, autoclickerDetectado_name, click_interval, toggleElement_text, reduction_percentage,
                        boton_repetir):
        try:
            self.autoclickerDetectado_name = autoclickerDetectado_name
            self.click_interval = click_interval
            self.activation_input = toggleElement_text
            self.reduction_percentage = reduction_percentage
            if boton_repetir == "Button.left":
                self.boton_repetir = mouse.Button.left
            elif boton_repetir == "Button.right":
                self.boton_repetir = mouse.Button.right
            elif boton_repetir == "KEY.SHIFT":
                self.boton_repetir = keyboard.Key.shift
            else:
                print("No se pudo escoger el botón a repetir")
        except Exception as e:
            print("Error inesperado durante la asignación de datos al autoclicker", e)

    def iniciarHilo(self):
        if self.click_thread is None or not self.click_thread.is_alive():
            print(f"{self.autoclickerDetectado_name} iniciado")
            self.stop_click_thread.clear()  # Resetea el evento de detención del hilo
            self.clicking = True
            self.resume_click_thread.set()  # Activa el evento para reanudar el hilo
            # Inicia el hilo para la función de autoclick
            self.click_thread = threading.Thread(target=self.clicker)
            self.click_thread.start()
        else:
            print(f"{self.autoclickerDetectado_name} reanudado")
            # El hilo ya está en ejecución, simplemente cambiar el estado de clicking
            self.resume_click_thread.set()  # Activa el evento de reanudación del hilo
            self.clicking = True

    def pausarHilo(self):
        self.resume_click_thread.clear()  # Desactiva el evento de pausa del hilo
        self.clicking = False
        print(f"{self.autoclickerDetectado_name} pausado")

    def estadoClicker(self):
        print()

    def clicker(self):
        self.next_click_time = time.time()
        while self.click_thread.is_alive():
            if not self.clicking:
                self.resume_click_thread.wait()  # Espera hasta que se active el evento para reanudar
                continue  # Continúa el bucle si el hilo fue reanudado

            if self.boton_repetir == keyboard.Key.shift:
                self.keyboard_controller.press(self.boton_repetir)
                time.sleep(self.click_interval)  # Ajustar el tiempo según sea necesario
                self.keyboard_controller.release(self.boton_repetir)
                time.sleep(self.click_interval)
            else:
                self.mouse_controller.click(self.boton_repetir, 1)
                self.next_click_time += self.click_interval
                sleep_time = max(0, self.next_click_time - time.time())

                self.stop_click_thread.wait(timeout=sleep_time)

                # Calcula sleep_aux proporcional al click_interval
                sleep_aux = self.click_interval * self.reduction_percentage

                time.sleep(sleep_aux)
