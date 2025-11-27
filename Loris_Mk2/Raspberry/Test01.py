#Program made by Daniele Guerra 2025/2026
#(=^.^=)
#è troppo tardi per cercare spiegazioni ma mai per cercare soluzioni - cit Sella il magnifico
###
#Codice per controllo Robot: LORIS-MK2
#Riceve dati da esp32 riguardo il campo e utilizza un modello per la stanza
###

#TO DO LIST
#()Inserire i sensori e le loro funzioni
#(v)Inserire comunicazione "unilaterale" con esp32
#()Inserire Funzione di aggiramento per ostacolo
#()Inserire la telecamera e interfacciarla 
#()Inserire Modello per riconoscimento palline all'interno del programma
#()Aggiungere le priorità di salvataggio delle palline
#()Inserire funzione per trovare l'area rossa e verde
import Library.Interface as interface
import Library.Communiction as Communiction
import Library.utils as utils
#from Library.utils import analyze_balls_grid
import sys, select, termios, tty

def key_pressed():
    dr, dw, de = select.select([sys.stdin], [], [], 0)
    return dr != []

old_settings = termios.tcgetattr(sys.stdin)
tty.setcbreak(sys.stdin.fileno())


Interface = interface.Interface()
esp32 = Communiction.Esp()
room = False # bool for checking when the room is completed.

def Pipotamus():
    print("PIPOTAMUS")

#MAIN
try:
    Pipotamus()
    while True :
        line = esp32.Read()
        print("DATA FROM ESP32: ",line)
        error = 50
        is_room = 0
        is_line = 0
        dist = 100
        end = 0
        error , is_room , is_line, dist , end = utils.Reader(line)
        
        if end == 1 and room:
            print("ZONA ROSSA RAGGIUNTA") 
            break # LA ZONA ROSSA è STATA RAGGIUNTA'
            
        if(is_room):
            print("implement ROOM")
            room = True
        if(dist <20):
            print("implementa aggiramento ostacolo")
            Interface.Stop()
        else:
            try:
                Interface.Fwd(error)
            except:
                print("nessun dato!")
        if key_pressed():
            key = sys.stdin.read(1)
            if key == 'q':
                print("Uscita dal ciclo")
                break
except KeyboardInterrupt:
    print("\nInterrotto manualmente (Ctrl+C).")
        
finally:
    print("END OF INFINITE CYCLE")
    Interface.Close()
    esp32.Close()
    print("SEI UN COGLIONE E' SBAGLIATO -By Favarel")
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
    