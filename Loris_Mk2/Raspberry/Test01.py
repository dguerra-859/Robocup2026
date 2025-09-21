#Program made by Daniele Guerra 2025/2026
#(=^.^=)
#è troppo tardi per cercare spiegazioni ma mai per cercare soluzioni - cit Sella il magnifico
###
#Codice per controllo Robot: LORIS-MK2
#Riceve dati da esp32 riguardo il campo e utilizza un modello per la stanza
###

#TO DO LIST
#Inserire i motori e funzioni necessarie
#Inserire i sensori e le loro funzioni
#Inserire comunicazione "unilaterale" con esp32
#Inserire Funzione di aggiramento per ostacolo
#Inserire la telecamera e interfacciarla 
#Inserire Modello per riconoscimento palline all'interno del programma
#Aggiungere le priorità di salvataggio delle palline
#Inserire funzione per trovare l'area rossa e verde


import Library.Interface as interface
import Library.Communiction as Esp
import Library.utils as utils

interface.Init_Interface()

room = False # bool for checking when the room is completed.

#MAIN
try:
    while True :
        line = Esp.Read()
        error , is_room , is_line, dist , end = utils.Reader(line)
        if end =="1" and room:
            break # LA ZONA ROSSA è STATA RAGGIUNTA' 
        if(is_room):
            print("implement ROOM")
            room = True
        if(dist <20):
            print("implementa aggiramento ostacolo")
        else:
            interface.Fwd(error)

        
finally:
    print("END OF INFINITE CYCLE")
    interface.Close()
    print("SEI UN COGLIONE E' SBAGLIATO")
    print("By Favarel")
    