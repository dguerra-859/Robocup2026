#file for utils by Daniele Guerra

import torch
import numpy as np
from PIL import Image

def Reader(line): # function for reading and colleting all the data from the esp32
    data =  line.split(" ")
    try:
        error = int(data[0])
    except:
        print("CANNOT CONVERTE THIS CORRECTION")
     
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

def preprocess_sector(sector):
    """
    Preprocessa il settore per il modello BallClassifier (PyTorch).
    """
    sector = Image.fromarray(sector).resize((64, 64))
    sector = np.array(sector).astype(np.float32) / 255.0  # normalizza
    if sector.ndim == 2:  # se è in scala di grigi, converti in RGB
        sector = np.stack([sector]*3, axis=-1)
    sector = np.transpose(sector, (2, 0, 1))  # da HWC a CHW
    sector = torch.tensor(sector).unsqueeze(0)  # aggiungi batch dimension
    return sector

def model_predict(model, sector_input, device='cpu'):
    """
    Restituisce le probabilità [argentata, nera, nessuna] per un settore.
    """
    model.eval()
    sector_input = sector_input.to(device)
    with torch.no_grad():
        output = model(sector_input)
        probs = torch.softmax(output, dim=1).cpu().numpy()[0]
    return probs  # array di 3 float

def analyze_balls_grid(image_path, model, device='cpu'):
    """
    Analizza un'immagine 500x500, la divide in una griglia 7x7 e restituisce una matrice 7x7x3
    con le probabilità di presenza di palline argentate, nere o nessuna pallina in ciascun settore.
    """
    img = Image.open(image_path).resize((500, 500))
    img_np = np.array(img)
    grid_size = 7
    sector_size = 500 // grid_size
    result_grid = np.zeros((grid_size, grid_size, 3))  # [argentata, nera, nessuna]

    for i in range(grid_size):
        for j in range(grid_size):
            x_start = i * sector_size
            y_start = j * sector_size
            sector = img_np[y_start:y_start+sector_size, x_start:x_start+sector_size]
            sector_input = preprocess_sector(sector)
            probs = model_predict(model, sector_input, device)
            result_grid[i, j] = probs

    return result_grid


