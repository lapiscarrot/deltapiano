import sys
import os
import numpy as np
import soundfile as sf
import librosa as lb
import pygame as pg
from PIL import Image

def make_surface_rgba(array):
    """Returns a surface made from a [w, h, 4] numpy array with per-pixel alpha
    """
    shape = array.shape
    if len(shape) != 3 and shape[2] != 4:
        raise ValueError("Array not RGBA")

    # Create a surface the same width and height as array and with
    # per-pixel alpha.
    surface = pg.Surface(shape[0:2], pg.SRCALPHA, 32)

    # Copy the rgb part of array to the new surface.
    pg.pixelcopy.array_to_surface(surface, array[:,:,0:3])

    # Copy the alpha part of array to the surface using a pixels-alpha
    # view of the surface.
    surface_alpha = np.array(surface.get_view('A'), copy=False)
    surface_alpha[:,:] = array[:,:,3]

    return surface

#2dabbc,cbffe5;abbc2d,ffe5cb
OFF_COLOR = np.array([0x2d,0xab,0xbc,0xff])
ON_COLOR = np.array([0xcb,0xff,0xe5,0xff])
DOFF_COLOR = np.array([0xab,0xbc,0x2d,0xff])
DON_COLOR = np.array([0xff,0xe5,0xcb,0xff])
COLORS = [[OFF_COLOR,ON_COLOR],[DOFF_COLOR,DON_COLOR]]

name_list = ['0','1','2','3','4','5','6','7','0oct','1oct','2oct','3oct','4oct','5oct','6oct','7oct','Oct','Semi']
images_list = [np.array(Image.open('images/'+c+'.png')).swapaxes(0,1) for c in name_list]

base_images_array = [[images_list[i],images_list[i+8]] for i in range(8)]+[[images_list[16]]*2,[images_list[17]]*2]
images_array = [[[[(d*COLORS[i][j]/255).astype(int) for j in range(2)] for i in range(2)] for d in c] for c in base_images_array]
surfs_array = images_array = [[[[make_surface_rgba(g) for g in f] for f in d] for d in c] for c in images_array]

x, sr = sf.read('B5.wav')

pg.mixer.init(frequency = sr, channels = 1, allowedchanges = 0)
pg.init()

fps_clock = pg.time.Clock()
FPS = 60

pitch_offsets = [i for i in range(-13,13)] #A#3 to B6

notes = [lb.resample(x,orig_sr=sr,target_sr=sr*2**(-o/12)) for o in pitch_offsets]
note_sounds = [pg.sndarray.make_sound((y*2**15).astype('int16')) for y in notes]
note_names = ['A#3',
              'B3','C4','C#4','D4','D#4','E4','F4','F#4','G4','G#4','A4','A#4',
              'B4','C5','C#5','D5','D#5','E5','F5','F#5','G5','G#5','A5','A#5',
              'B6']

screenDimensions = (768,256+24)
window = pg.display.set_mode(screenDimensions)
pg.display.set_caption('deltapiano')

RIGHT = [1073741903,108,1073741918]
LEFT = [1073741904,106,1073741916]
DOWN = [1073741905,107,1073741914]
UP = [1073741906,105,1073741920]
OCTAVE = [99]
SEMI = [115]

keys = [RIGHT,LEFT,DOWN,UP,SEMI,OCTAVE]
PLAY = [122]

held = [0,0,0,0,0,0]
play = False

arrow_table = [[2,1,7],[3,0,7],[4,5,6]]
scale = [0,2,4,5,7,9,11,12]

print('ready')

while True:
    window.fill((0,0,0))
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN:
            for k in range(len(keys)):
                if event.key in keys[k]:
                    held[k] = 1
            if event.key in PLAY:
                play = True
        elif event.type == pg.KEYUP:
            for k in range(len(keys)):
                if event.key in keys[k]:
                    held[k] = 0
    arrow = arrow_table[held[1]-held[0]+1][held[3]-held[2]+1]
    for i in range(10):
        window.blit(surfs_array[i][held[5]][held[4]][(i==arrow if i<8 else (held[5] if i==8 else held[4]))],(32*i,0))
    note = scale[arrow] - (12 if held[5] else 0) - (1 if held[4] else 0) + 13
    if play:
        print(arrow,held[4],held[5],note_names[note])
        note_sounds[note].play()
        play = False
    pg.display.update()
    fps_clock.tick(FPS)
