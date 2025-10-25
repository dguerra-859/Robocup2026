import serial
import time

class Esp:

    def  __init__(self):
        self.ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
        self.ser.reset_input_buffer()

        def Read(self):
            line = self.ser.readline().decode('utf-8').rstrip()
            print(line)
            time.sleep(0.1)
            return line