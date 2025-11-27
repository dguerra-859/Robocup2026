#file for utils by Daniele Guerra

import numpy as np

def Reader(line): # function for reading and colleting all the data from the esp32
    print("RAW DATA FROM ESP32: ", line)
    line = line.replace('<','')
    line = line.replace('>','')
    data =  line.split(",")
    
    try:
        error = float(data[0])
    except:
        print("CANNOT CONVERTE THIS CORRECTION" + data[0])
        error = 50
    try:
        is_room = int(data[1])
    except:
        print("CANNOT CONVERTE THIS DATA")
        is_room = 0
    try:
        is_line = int(data[2])
    except:
        print("CANNOT CONVERTE THIS DISTANCE")
        is_line = 0
    try:
        distance = int(data[3])
    except:
        print("CANNOT CONVERTE THIS DISTANCE")
        distance = 100
    try:
        end_section = int(data[4])
    except:
        print("CANNOT CONVERTE THIS DATA" )
        end_section = 0
    return error,is_room,is_line ,distance , end_section

def Error_fixation(error_fix):#function to fix the error with the range of dutycycle
               err_L = 0#PORTARE QUESTO PEZZO SU ESP POICHÈ SU PYTHON GIRA TROPPO LENTO !!! 
               err_R = 0
               #fixed = error_fix*1000
               #fixed = fixed/255
               #fixed = fixed/10
               fixed = error_fix#PROVA FINO A COMPLETAMENTO
               if fixed >50:
                    err_L =   fixed -50
               if fixed <50:
                    err_R =   fixed +50
               if fixed == 0:
                    err_R = 100
               if fixed == 100:
                    err_L = 100 
               return err_L , err_R

