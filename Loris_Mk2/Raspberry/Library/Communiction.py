import serial
import time

class Esp:#PROBLEMA GROSSO COL LA PERDITA DI DATI DALLA COMUNICAZIONE !! TROVARE UNA SOLUZIONE O UN MODO PER RIALLENIARE LA COMUNICAZIONE NEL MINOR TEMPO POSSIBILE!

    def try_connect(self):
        try:
            self.ser = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
            self.ser.reset_input_buffer()
            time.sleep(2)
            self.ser.write(b"a")
            time.sleep(0.1)
            
        except:
            print("CANNOT CONNECT TO THE ESP32!!")#FARE IN MODO CHE CON UNO SWITCH SI POSSA RINIZIALIZZARE LOGGETTO ESP IN MODODA IMMETTERLO IN COMUNICAZIONE!!
            



    def  __init__(self):# inserire try catch ed trovare un modo per mostrare quando non vi è collegamento
        self.try_connect()
    
    def Read(self):
        try:
            time.sleep(0.1)
            line = self.ser.read_until(b'>').decode().strip('<>')
        except:
            line = "<50,0,1,40,0>" # VALORE DI DEFAULT NEL CASO NON VI SIA COMUNICAZIONE
            print("CANNOT READ DATA FROM ESP32!!")
        print(line)
    
        return line

    def Close(self):
        try:
            self.esp32.ser.write(b"a\n")
            self.esp32.ser.close()
        except:
            print("CANNOT CLOSE THE SERIAL CONNECTION PROPERLY")