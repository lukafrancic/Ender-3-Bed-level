import serial
import time
from dataclasses import dataclass

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm


@dataclass
class Printer:
    '''
    Data class za shranjevanje lastnosti printerja

    ppr: points per row
    x_lim: interval dovoljenih pozicij v x smeri
    y_lim: interval dovoljenih pozicij v y smeri
    probe_offset: odmik probe od exstruderja v x in y smeri
    z_offset: odmik glave od postelje pri premikanju
    
    omejitev printerja -> na kaksnih pozicijah lahko uporabi probe 
    ni enako velikosti beda... itd. določi ročno z Repetierom
    Homaj printer in potem ročno premakni v robne pozicije in poskusi pognati G30
    '''
    ppr : int
    x_lim : list
    y_lim : list
    probe_offset : list
    z_offset : int


def command(ser, command, do_print = True):
    '''
    Funkcija za posiljanje ukazov na printer
    
    ser: Serial connection class
    command: ukaz, ki ga zelis poslati (ze dodan "\r\n")
    do_print: bool default True, izpisuje ukaze s printerja
    '''
    if do_print:
        print(f"\tPoslano: {command}\n")

    command = str.join(command, "\r\n")
    ser.write(str.encode(command))
    time.sleep(1)

    while True:
        line = ser.readline()
        if do_print:
            print(line)

        if line == b'ok\n':
            break


def command_probe(ser, do_print = True):
    '''
    Funkcija za posiljanje ukazov na printer. 
    Prirejeno za sprejemanje z_val pri merjenju beda.
    
    ser: Serial connection class
    do_print: bool default True, izpisuje ukaze s printerja

    returns
    z_val: list of floats [x,y,z]
    '''
    if do_print:
        print("\tPoslano: G30\n")

    command = str.join("G30", "\r\n")
    ser.write(str.encode(command))
    time.sleep(1)

    z_val = None

    while True:
        line = ser.readline()
        if do_print:
            print(line)

        if line != b'echo:busy: processing\n':
            if line == b'ok\n':
                break
            else:
                isbed = line.find(b'Bed')
                if isbed != -1:
                    line = line.decode()
                    data = line.split(sep = ' ')
                    z_val = float(data[-1])

    if z_val != None:
        return z_val
    

def get_grid(obj):
    '''
    Pripravi tocke vzorcenja v zig-zag vzorcu
    
    obj: printer obj

    returns X in Y meshgrid
    '''
    x = np.linspace(obj.x_lim[0], obj.x_lim[1], obj.ppr, dtype='int64')
    y = np.linspace(obj.y_lim[0], obj.y_lim[1], obj.ppr, dtype='int64')

    X, Y = np.meshgrid(x, y)

    # sj je cist logicno kaj se tle zgodi
    X[::-2] = X[::-2][:,::-1]

    return X, Y


def sort_Xz(X, z, obj):
    '''
    X: zig zag sortan X
    z: izmerjene vrednosti list like
    obj: printer obj

    returns X in Z meshgrid
    '''
    X[::-2] = X[::-2][:,::-1]

    z = np.array(z).reshape((obj.ppr, obj.ppr))
    z[::-2] = z[::-2][:,::-1]

    return X, z


def plotData(X, Y, Z):
    fig = plt.figure()
    ax = fig.add_subplot(projection='3d')

    ax.plot_wireframe(X, Y, Z, color='k')

    ax.set_xlabel("X")
    ax.set_ylabel("Y")

    ax.plot_wireframe(X, Y, Z,
                        linewidth=0, alpha=0.8)

    ax.plot_surface(X, Y, Z, cmap=cm.coolwarm,
                        linewidth=0, alpha=0.8)

    ax.plot_surface(X, Y, np.ones_like(X)*0.1, cmap=cm.coolwarm,
                        linewidth=0, alpha=0.3)

    ax.plot_surface(X, Y, -np.ones_like(X)*0.1, cmap=cm.coolwarm,
                        linewidth=0, alpha=0.3)
    plt.show()


if __name__ == '__main__':

    obj = Printer(
        ppr = 3,
        x_lim = [50, 215],
        y_lim = [50, 215],
        probe_offset = [-40, -40],
        z_offset = 12
    )

    X, Y = get_grid(obj)

    z_list = []

    ser = serial.Serial("COM3", 115200)

    time.sleep(5)

    # do not use existing mesh bed
    command(ser, "M420 S0")
    command(ser, "G28")


    for xi, yi in zip(X.flatten(), Y.flatten()):
        line = f"G01 X{xi} Y{yi} Z{obj.z_offset}"

        command(ser, line)
        z_val = command_probe(ser)

        z_list.append(z_val)

    command(ser, "G01 X100 Y100 Z20")

    ser.close()

    X, Z = sort_Xz(X, z_list, obj)

    z_min, z_max = np.min(Z), np.max(Z)

    print(Z)

    print(f"z_avg:  {np.average(Z)} mm\n"
          f"z_max:  {z_max} mm\nz_min:  {z_min} mm\n"
          f"z_diff: {z_max-z_min} mm\n"
          )

    plotData(X, Y, Z)