#file for utils by Daniele Guerra

import numpy as np

def Reader(line): # function for reading and colleting all the data from the esp32
    data =  line.split(" ")
    try:
        error = int(data[0])
    except:
        print("CANNOT CONVERTE THIS CORRECTION")
        error = 50
    try:
        is_room = int(data[1])
    except:
        print("CANNOT CONVERTE THIS DATA")
    try:
        is_line = int(data[2])
    except:
        print("CANNOT CONVERTE THIS DATA")
    try:
        distance = int(data[3])
    except:
        print("CANNOT CONVERTE THIS DISTANCE")
    try:
        end_section = int(data[4])
    except:
        print("CANNOT CONVERTE THIS DATA")
    return error,is_room,is_line ,distance , end_section



