import serial
import time
#forse bisogna metterlo dentro una funzione di inizializzazione o una classe
ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
ser.reset_input_buffer()

def Read():
    line = ser.readline().decode('utf-8').rstrip()
    print(line)
    time.sleep(0.1)
    return line