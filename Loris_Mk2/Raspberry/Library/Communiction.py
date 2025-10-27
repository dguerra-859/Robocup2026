import serial
import time

class Esp:

    def  __init__(self):# inserire try catch ed trovare un modo per mostrare quando non vi è collegamento
        try:
            self.ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
            self.ser.reset_input_buffer()
        except:
            print("CANNOT CONNECT TO THE ESP32!!")#FARE IN MODO CHE CON UNO SWITCH SI POSSA RINIZIALIZZARE LOGGETTO ESP IN MODODA IMMETTERLO IN COMUNICAZIONE!!
            

    def Read(self):
        try:
            line = self.ser.readline().decode('utf-8').rstrip()
        except:
            line = "50 1 1 40 1"
        print(line)
        time.sleep(0.1)
        return line