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

pg.mixer.init(frequency = sr, size = -16, channels = 1, allowedchanges = 0)
pg.init()

fps_clock = pg.time.Clock()
FPS = 60

screenDimensions = (768,256+24)
window = pg.display.set_mode(screenDimensions)
pg.display.set_caption('terpstra')

KEYARRAY = [[27,
             1073741882,
             1073741883,
             1073741884,
             1073741885,
             1073741886,
             1073741887,
             1073741888,
             1073741889,
             1073741890,
             1073741891,
             1073741892,
             1073741893,
             1073741897,
             127,
             1073741898,
             1073741901,
             1073741899,
             1073741902],
            [96,
             49,
             50,
             51,
             52,
             53,
             54,
             55,
             56,
             57,
             48,
             45,
             61,
             8,
             1073741907,
             1073741908,
             1073741909,
             1073741910],
            [9,
             113,
             119,
             101,
             114,
             116,
             121,
             117,
             105,
             111,
             112,
             91,
             93,
             92,
             1073741919,
             1073741920,
             1073741921],
            [1073741881,
             97,
             115,
             100,
             102,
             103,
             104,
             106,
             107,
             108,
             59,
             39,
             13,
             1073741916,
             1073741917,
             1073741918,
             1073741911],
            [1073742049,
             122,
             120,
             99,
             118,
             98,
             110,
             109,
             44,
             46,
             47,
             1073742053,
             1073741913,
             1073741914,
             1073741915,
             1073741912]]

SPACE = 32

heldarray = [[False for d in c] for c in KEYARRAY]
sustainedarray = [[False for d in c] for c in KEYARRAY]
spaceheld = False


pitch_offsets = [i for i in range(-13,13)] #A#3 to B6

notes = [lb.resample(x,orig_sr=sr,target_sr=sr*2**(-o/12)) for o in pitch_offsets]
note_sounds = [pg.sndarray.make_sound((y*2**15).astype('int16')) for y in notes]
note_names = ['A#3',
              'B3','C4','C#4','D4','D#4','E4','F4','F#4','G4','G#4','A4','A#4',
              'B4','C5','C#5','D5','D#5','E5','F5','F#5','G5','G#5','A5','A#5',
              'B6']

#RESAMPLEARRAY = [[lb.resample(x,orig_sr=sr,target_sr=sr*2**(-(-2)/12)*2**(-(-26+1*i+3*j)/19)) for j in range(len(KEYARRAY[i]))] for i in range(len(KEYARRAY))]
RESAMPLEARRAY = [[lb.effects.pitch_shift(lb.effects.time_stretch(x,rate=0.30)[1200:],sr=sr,n_steps=(-26+1*i+3*j)/19-2/12-1,bins_per_octave=1) for j in range(len(KEYARRAY[i]))] for i in range(len(KEYARRAY))]
NOTEARRAY = [[pg.sndarray.make_sound((d*2**15).astype('int16')) for d in c] for c in RESAMPLEARRAY] #aaah i need to use channels for sustain
IDARRAY = [[sum(len(c) for c in KEYARRAY[:i])+j for j in range(len(KEYARRAY[i]))] for i in range(len(KEYARRAY))]

print('ready')

while True:
    window.fill((0,0,0))
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN:
            for i in range(len(KEYARRAY)):
                for j in range(len(KEYARRAY[i])):
                    if event.key == KEYARRAY[i][j]:
                        heldarray[i][j] = True
                        sustainedarray[i][j] = True
                        NOTEARRAY[i][j].play()
                        #play note (ahhhh i need to use channels)
            if event.key == SPACE:
                spaceheld = True
        elif event.type == pg.KEYUP:
            for i in range(len(KEYARRAY)):
                for j in range(len(KEYARRAY[i])):
                    if event.key == KEYARRAY[i][j]:
                        heldarray[i][j] = False
                        if not spaceheld:
                            sustainedarray[i][j] = False
                            NOTEARRAY[i][j].stop()
                            #end note if not sustained
            if event.key == SPACE:
                spaceheld = False
                for i in range(len(KEYARRAY)):
                    for j in range(len(KEYARRAY[i])):
                        if not heldarray[i][j]:
                            sustainedarray[i][j] = False
                            NOTEARRAY[i][j].stop()
                            #end unheld notes
    #arrow = arrow_table[held[1]-held[0]+1][held[3]-held[2]+1]
    for i in range(len(KEYARRAY)):
        for j in range(len(KEYARRAY[i])):
            window.blit(surfs_array[0][0][sustainedarray[i][j] and not heldarray[i][j]][heldarray[i][j]],(20*j+10*i,20*i))
    #note = scale[arrow] - (12 if held[5] else 0) - (1 if held[4] else 0) + 13
    #if play:
        #print(arrow,held[4],held[5],note_names[note])
        #note_sounds[note].play()
        #play = False
    pg.display.update()
    fps_clock.tick(FPS)
