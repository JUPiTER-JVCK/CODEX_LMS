from lib import *
from more import SHELF
import base64, hashlib
from pathlib import Path
import samples

LABS = Path(__file__).resolve().parents[1] / 'labs/images'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


RAW = shipped('paper.dng')

blocks = [
    P('[File Formats](#formats/numbers) began with a picture as a grid of numbers, and [Sound](#sound) measured air into numbers. Where does a picture’s grid come from, and what colour is `255 0 0`? The file that a camera’s sensor fills, shown untouched, is dark, green and chequered. Nothing is broken. This chapter does, step by step, what a phone does before you see the photograph.'),

    H2('From light to a grid: the sensor counts', 'sensor'),
    P('A camera’s sensor is a grid of light meters, one for each pixel, called **photosites**. Light arrives in tiny portions, photons. While the shutter is open, some of the arriving photons free electrons, and the photosite collects them. The part that does this is a photodiode, a small component that turns light into electric charge. The share of photons that succeed is the **quantum efficiency**, and it depends on the colour of the light. The camera reads out the charge and applies **gain**, a multiplier on the measured signal. It then rounds the result to a whole number. The rounding is quantisation again, as in [Sound](#sound/bits).'),
    P('The stored number is close to proportional to the light: twice the light, twice the count above the floor. The floor is the **black level**, what the sensor reads in the dark, and it is not zero. The ceiling is the **white level**. A photosite that reaches it has [clipped](#sound/bits): its number means “this much or more”, and no later step finds out how much more. A **blown highlight** is a bright part of a photograph, a white sky or a dress, that clipped and so shows no detail.'),
    ASCII('''
                       ⟪d:in the shade⟫       ⟪d:a grey card⟫       ⟪d:a lamp⟫
                                                             ⟪r:~ ~ ~ ~⟫   what runs over is lost
     ⟪d:white level⟫       │         │        │         │        │⟪y:▒▒▒▒▒▒▒▒▒⟫│
                       │         │        │         │        │⟪y:▒▒▒▒▒▒▒▒▒⟫│
                       │         │        │⟪y:▒▒▒▒▒▒▒▒▒⟫│        │⟪y:▒▒▒▒▒▒▒▒▒⟫│
                       │⟪y:▒▒▒▒▒▒▒▒▒⟫│        │⟪y:▒▒▒▒▒▒▒▒▒⟫│        │⟪y:▒▒▒▒▒▒▒▒▒⟫│
     ⟪d:black level⟫       │⟪d:░░░░░░░░░⟫│        │⟪d:░░░░░░░░░⟫│        │⟪d:░░░░░░░░░⟫│
                       └─────────┘        └─────────┘        └─────────┘
     ⟪d:in the file⟫           ⟪w:88⟫                ⟪w:208⟫                ⟪w:1023⟫
    '''),
    P('It is like measuring rain with cups. A full cup says nothing about the rain that fell after it was full.'),
    P('Light itself arrives at random moments. A patch that should give 100 electrons gives about 100, with a spread of √100 = 10. One that should give 10,000 spreads by 100, which is ten times less in proportion. This **shot noise** is why the dark parts of a photograph look grainy.'),
    RUN('''
    for light in (0.03, 0.18, 0.50, 0.90):
        for exposure in (1, 4):
            dn = min(1023, 64 + round(800 * light * exposure))
            print(light, exposure, dn)
    ''', out='0.03 1 88\n0.03 4 160\n0.18 1 208\n0.18 4 640\n0.5 1 464\n0.5 4 1023\n0.9 1 784\n0.9 4 1023'),
    P('This toy sensor has a black level of 64 and a white level of 1023, the largest number of 10 bits. Each pair of lines shows one patch. For the second line the shutter stays open four times as long, so four times as much light arrives. The dark patches gain from the longer exposure: they climb further away from the floor. The two bright ones both print 1023. In the scene one was almost twice as bright as the other, and in the file they are the same.'),
    P('More bits do not raise that ceiling. How much charge fits into a photosite is fixed by its construction, and extra bits only cut the way from floor to ceiling into finer steps.'),
    WIDGET('imgsensor', id='images-sensor', title='Fill the photosites', about='Four grey patches, one sensor. Change the exposure and see which numbers can still be turned back into light.'),
    P('Start at the shortest exposure. Every patch can be worked back, but the darkest stands only a few steps above the floor. Then go up until the first patch touches the dashed line. A photographer who wants to keep the sky exposes for the brightest part that matters and accepts noise in the shadows.'),

    H2('One colour per pixel, and the guess for the other two', 'colour-filter'),
    P('A photosite counts electrons. It cannot tell which colour of light freed them. So most cameras put a mosaic of red, green and blue filters on the grid, one filter for each photosite. Bryce Bayer at Kodak patented the usual arrangement ([US 3,971,065](https://patentimages.storage.googleapis.com/89/c6/87/c4fb7fbb6d0a0d/US3971065.pdf), 1976). Half of its filters are green, a quarter are red and a quarter blue. Green is doubled because the eye takes most of its sense of detail from it.'),
    ASCII('''
     ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫             ⟪b:B⟫   ⟪g:G⟫   ⟪b:B⟫
     ⟪g:G⟫ ⟪b:B⟫ ⟪g:G⟫ ⟪b:B⟫ ⟪g:G⟫ ⟪b:B⟫               ⟪d:\\ | /⟫        red    measured here
     ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫             ⟪g:G⟫ ⟪d:-⟫ ⟪r:R⟫ ⟪d:-⟫ ⟪g:G⟫      green  the mean of 4 sides
     ⟪g:G⟫ ⟪b:B⟫ ⟪g:G⟫ ⟪b:B⟫ ⟪g:G⟫ ⟪b:B⟫               ⟪d:/ | \\⟫        blue   the mean of 4 corners
     ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫ ⟪r:R⟫ ⟪g:G⟫             ⟪b:B⟫   ⟪g:G⟫   ⟪b:B⟫
     ⟪d:the mosaic⟫              ⟪d:around one red site⟫
    '''),
    P('So the sensor delivers one number for each pixel, and the other two must be estimated from the neighbours. That is **demosaicing**. The plainest method, bilinear, takes the mean of the nearest sites that measured the missing colour. ([Resampling](#opencv/image-resampling) uses the same method between pixels.) Take a red site that measured 200. Its four sides, all green, read 100, 110, 90 and 100, and their mean is 100. Its four corners, all blue, read 40, 50, 60 and 50, and their mean is 50. The pixel becomes (200, 100, 50).'),
    P('At a blue site the roles of red and blue are swapped. At a green site there are only two neighbours of each other colour: one pair lies left and right, the other above and below. Which is which depends on the row.'),
    P('On smooth areas the guess is good. On detail as fine as the mosaic it fails. Photograph vertical black and white stripes, one pixel wide, with white on the columns that hold the red filters. Every red site is on white and every blue site on black. Bilinear demosaicing gives red 255 and blue 0 everywhere, with green between them, on average 127.5. **A black and white scene comes out orange.** Shift the stripes by one pixel and it comes out azure blue. (These are the sensor’s numbers as they are, without the curve of the next section.)'),
    P('This is **false colour**, a cousin of the [aliasing](#sound/aliasing) in sound and in shrunken pictures. Cleverer methods look for edges before they average. They fail in other places, because no method knows what was not measured. The guess resembles a choir in which everybody knows every second word and takes the rest from the neighbours: fine for a hymn, not for a tongue-twister.'),
    WIDGET('imgmosaic', id='images-mosaic', title='What the mosaic makes of a black and white scene', about='The middle of a larger picture. The numbers are shown as they are, from 0 to 255. Choose a scene and a method, then move the marked pixel.'),
    P('Move the mark from a red site to the blue one diagonally below it, and read where each value comes from. The blue site was measured on black, so its red is a pure guess, and a wrong one. Then switch to the nearest-neighbour method, which copies one site instead of averaging. The orange breaks up into red and yellow rows, and the average colour is the same. On flat grey both methods are right.'),

    H2('The stored number is not the amount of light', 'transfer'),
    P('The sensor counts in proportion to the light. Picture files do not. **sRGB** is a standard that gives stored red, green and blue values a shared meaning. An 8-bit sRGB file stores each value from 0 to 255 using a curve called the **transfer function**. With the stored value `c` and the light both written as numbers from 0 to 1, these are the two directions, each with a straight piece near black:'),
    TEXT('''
    c <= 0.04045        light = c / 12.92
    above               light = ((c + 0.055) / 1.055) ** 2.4

    light <= 0.0031308  c = 12.92 * light
    above               c = 1.055 * light ** (1 / 2.4) - 0.055
    '''),
    P('Take the stored value 128. Then `c = 128 / 255` is about half, but the light is only 21.6 % of full. Half the light is stored as 188. The curve is often called **gamma**, after the exponent in its simple form, `light = c ** gamma`.'),
    P('Why the detour? It gives the shadows more codes. With the curve, 26 of the 256 codes lie below 1 % of full light. Stored in proportion, 8 bits would have only 3 codes there, and a dark wall would show **banding**: visible stripes where a smooth gradient jumps from one code to the next. Telephone sound does the same with the uneven steps of [G.711](#sound/pcm). Read a stored value like a ruler that has fine marks near zero and coarse ones further up: by its label, not by the distance.'),
    RUN('''
    def light(v):
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    print(round(light(128), 3), round(light(188), 3))
    print(sum(light(v) < 0.01 for v in range(256)), "codes below 1 % light")
    ''', out='0.216 0.503\n26 codes below 1 % light'),
    P('The consequence reaches every program that touches pixels: arithmetic on stored numbers is not arithmetic on light. Shrink a chequerboard of 0 and 255 until each pixel covers one dark and one bright square. Average the numbers and you get 128, visibly too dark. To do it properly, take three steps:'),
    OL('Turn each value into light: 0 becomes 0, and 255 becomes 1.',
       'Average the light: 0.5.',
       'Send the average back through the curve: 188.'),
    P('Blurring, resizing and blending are all averages, so they belong in the middle of such a sandwich. A program that skips the outer steps makes fine bright detail, such as stars or wires in the sun, darker when it shrinks a picture.'),
    P('Brightness follows the same rule. From linear red, green and blue (numbers in proportion to light) it is `0.2126 R + 0.7152 G + 0.0722 B`. [OpenCV’s greyscale weights](#opencv/light-and-colour) are different and are applied to stored values, so their sum is not a measure of light. Television has transfer functions of its own: the HDR curves PQ and HLG are in [TV, HDMI and DisplayPort](#hdmi/chroma).'),
    WIDGET('imggamma', id='images-gamma', title='Numbers against light', about='Move a stored value along the curve. Below it, a flat patch stands between two pieces of a fine board: compare the two ways of averaging.'),
    P('Look at how much light one more number adds, near 10 and near 250. Then watch the flat patch. Averaged by the numbers it stands out dark, and averaged by the light it melts into the board. Stand a few steps back, because the board only mixes in your eye when its squares are too small to see. If your browser is zoomed, set it to 100 %.'),

    H2('Gamut and white point: which red is 255, 0, 0?', 'gamut'),
    P('Your eye has three kinds of receptor for colour, so three numbers can describe a colour, and different mixtures of light can look alike. (Light is a wave, and each pure colour of the rainbow has its own wavelength.) The international lighting commission (CIE) defined a reference set of three such numbers, **XYZ**. Work out `x = X/(X+Y+Z)` and `y = Y/(X+Y+Z)`, and every colour becomes a point on a flat map, the **chromaticity diagram**. More of the same light makes X, Y and Z larger by the same factor, so x and y stay the same. The map shows colour without brightness. The lab below draws it. Along its curved edge lie the colours of single wavelengths, and every mixture lies inside.'),
    P('A screen mixes three **primaries**, its own red, green and blue, each from nothing to full. ([How a panel makes them](#hdmi/panels) is another story.) Everything it can mix is its **gamut**: the colours whose three linear values lie from 0 to 1. So `255, 0, 0` means only “the most of this device’s red”. Three tins of paint work the same way. Nothing you mix is purer than a tin, and “one spoon of red” depends on whose tin it is.'),
    TABLE(['Space', 'Red x, y', 'Green x, y', 'Blue x, y', 'White'], [
        ['sRGB (same as BT.709)', '0.640, 0.330', '0.300, 0.600', '0.150, 0.060', 'D65'],
        ['Display P3', '0.680, 0.320', '0.265, 0.690', '0.150, 0.060', 'D65'],
        ['BT.2020', '0.708, 0.292', '0.170, 0.797', '0.131, 0.046', 'D65'],
    ]),
    P('sRGB is the everyday space of the web, and BT.709 is high-definition television. Display P3 comes from Apple. BT.2020 belongs to ultra-high-definition television. On the diagram, the mixtures of three primaries fill the triangle between them. The triangle leaves brightness out, so triangle and numbers can disagree: a colour inside it may still need more than full from one channel. The pure blue of P3 sits exactly on the blue corner of sRGB, the same x and y. In linear sRGB it is (0, 0, 1.098): more than full, and therefore outside the gamut.'),
    P('The **white point** is the colour of all three primaries at full. D65, at x 0.3127 and y 0.3290, is the white of daylight at about 6500 K. D50, used inside ICC profiles, is warmer. A **colour space** is three things together: primaries, white point and transfer function. Display P3 uses the curve of sRGB with other primaries.'),
    CALLOUT('note', 'Three kinds of white', 'The white *level* is the sensor’s ceiling. The white *point* is the colour that a space calls white. White *balance*, below, is the correction that turns a grey card grey.'),
    P('To convert a colour from one space to another, undo the curve, go to XYZ with one matrix, go on to the other space with a second one, and apply its curve. A matrix is here a table of nine numbers: each new value is one row times the three old values, added up. The two matrices can be multiplied beforehand into one. Follow the pure red of sRGB into P3. Its linear values are (1, 0, 0), so only the first column of the matrix counts, and the result is (0.8225, 0.0332, 0.0171). The curve turns that into (234, 51, 35). The same red needs less than full red in P3, and a little of the other two, because P3’s own red is purer.'),
    RUN('''
    def encode(v): return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055

    # linear sRGB to linear P3
    to_p3 = [(0.8225, 0.1775, 0.0), (0.0332, 0.9668, 0.0), (0.0171, 0.0724, 0.9105)]
    for name, rgb in ("red", (1, 0, 0)), ("green", (0, 1, 0)):
        p3 = [sum(m * v for m, v in zip(row, rgb)) for row in to_p3]
        print(name, [round(255 * encode(v)) for v in p3])
    ''', out='red [234, 51, 35]\ngreen [117, 251, 76]'),
    P('In the other direction it does not fit. P3’s pure red is `(1.225, -0.042, -0.020)` in linear sRGB: more than all the red and less than no green. It is **out of gamut**. A converter must clip it, or squeeze the whole picture a little to make room.'),
    WIDGET('imggamut', id='images-gamut', title='Does it fit into the other space?', about='A pure colour of one space, seen from another. The swatch is drawn in sRGB. Where the true colour lies outside, it is clipped and hatched.'),
    P('Try red both ways, then blue both ways. The red of P3 lies outside the smaller triangle. The blue of P3 lies on the common corner, and only the numbers show that it does not fit. White is the same point for both spaces.'),
    P('**White balance** is the camera’s side of the same idea. Under a warm lamp a grey card, which reflects red, green and blue equally, sends out more red than blue, and the filters add their own differences. Your eye adapts, and a file does not. So photograph something grey, and multiply each channel by a gain that makes the three numbers of the card equal. Green stays as it is, and the other two follow it:'),
    RUN('''
    R, G, B = (v - 64 for v in (150, 237, 172))     # a grey card, black level 64
    print(round(G / R, 2), 1, round(G / B, 2))
    ''', out='2.01 1 1.6'),

    H2('Colour profiles: the label that travels with the numbers', 'profiles'),
    P('The numbers in a file do not say which space they are in. A **colour profile** does. The common kind is the **ICC profile**, named after the International Color Consortium: a small binary file that can stand alone or be embedded in a JPEG, PNG or TIFF file.'),
    P('It begins with a header of 128 bytes. Bytes 0 to 3 hold the size of the profile. Byte 12 starts the class, `mntr` for a display, and byte 16 the kind of data, `RGB `. At byte 36 stand the letters `acsp`, by which a program recognises the format. After the header comes a table of tags. A display profile like that of sRGB holds the three primaries (`rXYZ`, `gXYZ`, `bXYZ`), a curve for each channel (`rTRC` and its two sisters) and a white point (`wtpt`).'),
    P('PNG also has short forms, as [chunks](#formats/chunks). If a file has several, the first of this list counts: `cICP`, code numbers for a standard space; `iCCP`, a whole ICC profile, compressed; `sRGB`, which only says that the space is sRGB; then `cHRM` with `gAMA`, the primaries, the white point and the exponent of the curve.'),
    P('Two verbs look alike and do opposite things:'),
    UL('**Assign** changes the label and keeps the numbers. The colours change. It is right only when the old label was wrong or missing.',
       '**Convert** (macOS says *match*) changes the numbers so that the colours stay, as far as the new gamut allows. The **rendering intent** decides what happens to the rest. There are four. The two you meet most are *perceptual*, which squeezes the whole picture a little, and *media-relative colorimetric*, which keeps the colours that fit and moves only the rest. The others are saturation and ICC-absolute colorimetric.'),
    P('Think of a recipe that says “oven at 200”. Relabel °C as °F and the cake changes. Convert the figure to 392 °F and the cake stays.'),
    WIDGET('imgprofile', id='images-profile', title='Change the label, or change the numbers', about='A file with one colour and a label. Press the buttons in any order and watch what stays the same.'),
    P('Assign first: the numbers stay and the colour moves out to P3’s red. Start again and convert: now the numbers move and the colour stays. Then remove the profile. The converted numbers are read as sRGB, and the red turns dull. Assigning Display P3 brings it back, because the numbers were right all the time.'),
    P('The last case is the common accident. On the web, a picture without a label must be treated as sRGB, so a picture with a wide gamut that loses its profile looks too dull. Stripping [metadata](#formats/metadata) for privacy is good, but `exiftool -all=` removes the profile too. On a test picture, version 12.76 said so:'),
    TERM(sample=False, code='''
    $ exiftool -all= copy.jpg
    Warning: ICC_Profile deleted. Image colors may be affected - copy.jpg
        1 image files updated
    '''),
    P('For a JPEG, this form removes the private data and keeps the profile and the tags for the colour space. On the same picture the position and the artist’s name were gone afterwards, and the profile was still there:'),
    SH('exiftool -all= --icc_profile:all -tagsfromfile @ -colorspacetags photo.jpg'),
    P('Share `photo.jpg`, not the `photo.jpg_original` that ExifTool leaves beside it: that one still holds everything.'),

    H2('Raw files: the sensor’s numbers and the instructions', 'raw'),
    P('A **raw file** keeps the numbers from before the camera made its choices. It relates to a finished picture as a negative to a print: the negative holds what was caught, the print what somebody decided. Camera makers have their own raw formats. Adobe’s **DNG** (digital negative) is a published one. It is built on TIFF: a list of numbered **tags**, much as in [Exif](#formats/metadata), and the pixel data.'),
    TABLE(['Tag', 'Number', 'Says'], [
        ['`CFAPattern`', '33422', 'which filter sits where'],
        ['`BlackLevel`, `WhiteLevel`', '50714, 50717', 'floor and ceiling'],
        ['`AsShotNeutral`', '50728', 'what a neutral grey looked like to the camera: the white balance'],
        ['`ColorMatrix1`', '50721', 'how XYZ maps to this camera’s colours'],
    ]),
    P('A tag gives instructions and changes nothing. The numbers beside it stay as the sensor delivered them, so another program, or you in ten years, can decide again. That is the reason to keep a raw file.'),
    P('Turning it into a picture is called **developing**. The order here is this chapter’s own simplified pipeline:'),
    OL('Black level: subtract the floor and divide by the distance to the ceiling, so that the numbers run from 0 to 1.',
       'White balance: divide each number by the neutral value of its own filter, here 0.5, 1 and 0.625. That is the same as multiplying by the gains 2, 1 and 1.6.',
       'Demosaic: guess the two missing colours of every pixel.',
       'Matrix: go from the camera’s colours to a standard space. The filters overlap, so the camera’s red also contains some green light, and the matrix takes that out again.',
       'Curve: send the light through the transfer function and round to 8 bits.'),
    P('Follow one grey card through it. Its three numbers come from three neighbouring pixels, one under each filter:'),
    TABLE(['Stage', 'R', 'G', 'B'], [
        ['raw', '150', '237', '172'],
        ['minus black 64', '86', '173', '108'],
        ['÷ (1023 − 64)', '0.090', '0.180', '0.113'],
        ['white balance', '0.179', '0.180', '0.180'],
        ['matrix', '0.179', '0.181', '0.180'],
        ['sRGB value', '117', '118', '118'],
    ]),
    RUN('''
    def encode(v): return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055

    raw, neutral = (150, 237, 172), (0.5, 1.0, 0.625)      # the grey card; AsShotNeutral
    linear = [(v - 64) / (1023 - 64) for v in raw]
    balanced = [v / n for v, n in zip(linear, neutral)]
    print([round(v, 3) for v in balanced])
    print([round(255 * encode(v)) for v in balanced])
    ''', out='[0.179, 0.18, 0.18]\n[117, 118, 118]'),
    P('The program leaves the matrix out. For this grey patch the matrix changes the linear values by less than a thousandth, and the rounded sRGB values stay the same. Coloured patches need it. The matrix step is a shortcut here: it takes the balanced numbers to be in D65 already, and the file of this chapter is made that way. A real camera’s file can carry further matrices, which this program ignores.'),
    P('A phone does much more. It can merge several exposures, remove noise, sharpen and set a tone, and it writes the result as [HEIF](#images/heic) or [JPEG](#images/jpeg). Not every `.dng` is a mosaic, either. Apple’s **ProRAW** is a DNG that has already been demosaiced: it holds three channels for each pixel, stored through a curve that saves bits.'),
    WIDGET('imgdevelop', id='images-develop', title='Develop it, one switch at a time', about='The raw file of this chapter’s project: 64 by 48 pixels from a made-up camera. White and grey stand at the top left, and red stands below white.', raw=RAW['b64']),
    P('Switch the steps on from left to right and watch the grey patch. Black level alone hardly changes the picture. White balance takes the green cast away, the matrix makes the colours stronger, and the curve makes everything brighter. Then leave out one step in the middle. Black level and white balance belong together: gains multiply the floor too, if it is still there. The fine black and white stripes at the bottom stay coloured whatever you do.'),

    H2('HDR photography: bracket, merge, tone map', 'hdr-photo'),
    P('A room with a window can span more than one exposure holds. Either the shadow drowns at the floor, or the window clips. **Bracketing** takes several exposures of the same scene. Here are five patches of a room, measured without noise by a sensor that a light of 1 fills at exposure 1. The black level is already subtracted:'),
    TABLE(['Exposure', 'shadow 0.004', 'wall 0.05', 'face 0.6', 'paper 4', 'window 40'], [
        ['1', '4', '51', '614', '1023', '1023'],
        ['1/8', '1', '6', '77', '512', '1023'],
        ['1/64', '0', '1', '10', '64', '639'],
    ]),
    P('**Merging** works pixel by pixel: take the longest exposure that did not clip, and divide its number by the exposure. The longest, because it stands highest above noise and rounding. It is like asking three witnesses at different distances from a siren: believe the nearest one who was not deafened. Division works because raw numbers are in proportion to light. With JPEG files the camera’s curve has to be [recovered first](https://www.pauldebevec.com/Research/HDR/debevec-siggraph97.pdf).'),
    P('The merged picture spans 10,000 to 1, and an 8-bit sRGB file cannot hold that: its smallest step above black is 1/3295 of full light. **Tone mapping** squeezes the range. Dividing everything by the largest value is the obvious way, and it sends the shadow to 0. Erik Reinhard and his colleagues published a [simple curve](https://www-old.cs.utah.edu/docs/techreports/2002/pdf/UUCS-02-001.pdf) in 2002, `L / (1 + L)`. A small L is almost unchanged, because it is divided by little more than 1. A large one approaches 1 and never reaches it.'),
    P('Before the curve, the whole scene is scaled so that its average lands on 0.18, a middle grey. Take the mean of the logarithms and raise the base to that mean to get back to light units. This geometric mean reduces the influence of one bright window. For the five patches this average is about 0.45, and the scale is 0.4. The wall, 0.05, becomes 0.02 and stays 0.02. The window, 40, becomes 16, and the curve makes 0.94 of it. In the file the five read 5, 38, 122, 206 and 248: all different, all in order.'),
    WIDGET('imghdr', id='images-hdr', title='Three exposures, one screen', about='Choose which exposures you have and how their light is squeezed into 8 bits.'),
    P('Stay with one exposure and try all three ways of showing it. None of them separates two patches that both clipped. Now merge. The light is all there, and yet cutting off above 1 throws the bright end away again, and dividing by the largest loses the dark end. Bracketing adds measurements. Tone mapping only rearranges what was measured.'),
    P('“HDR” names two things. Here it means catching a wide range, often to show it on an ordinary screen. In [TV, HDMI and DisplayPort](#hdmi/chroma) it means showing a wide range on a screen that can. An iPhone does the first by default whenever it helps. Some phone pictures bridge the two with a **gain map**, a second small image inside the JPEG that says how much to brighten each pixel on an HDR screen.'),

    H2('Raster and vector: a grid or a set of instructions', 'raster-vector'),
    P('Everything so far is **raster**: a grid of samples. A **vector** picture stores shapes, and a program draws them into a grid only when they are shown. The difference is that between a photograph of a scarf and its knitting pattern.'),
    P('`<circle cx="4" cy="4" r="4"/>` is 29 bytes, however large the circle is drawn. (To resize it, give the [`<svg>`](#xml/svg) around it a `viewBox`, the part of the drawing that is fitted into the output.) Raster grows with the area. Eight-bit RGB costs width × height × 3 bytes before compression: 192 bytes for 8 × 8 pixels and 768 for 16 × 16. A full 1920 × 1080 picture has just over 2 million pixels and takes 6,220,800 bytes.'),
    RUN('''
    for n in (8, 16):
        r = n / 2
        for y in range(n):
            print("".join("#" if (x+.5-r)**2 + (y+.5-r)**2 <= r*r else "." for x in range(n)))
    ''', out='''
    ..####..
    .######.
    ########
    ########
    ########
    ########
    .######.
    ..####..
    .....######.....
    ...##########...
    ..############..
    .##############.
    .##############.
    ################
    ################
    ################
    ################
    ################
    ################
    .##############.
    .##############.
    ..############..
    ...##########...
    .....######.....
    '''),
    P('The same circle, drawn twice from its description. The second grid is truly finer. Enlarging the first grid could only have invented values between its samples, which is [resampling](#opencv/image-resampling).'),
    P('Which should you use? Vector suits whatever was drawn: logos, diagrams, maps and letters. Most fonts are vector pictures too. A vector picture stays sharp at any size, and a program can change a single shape. A photograph has no short list of shapes, so it stays raster. When a drawing must become raster, as an icon or for a service that takes only PNG, keep the vector file as the original and export every size from it.'),

    H2('Inside a PNG: nothing is lost', 'png'),
    P('[File Formats](#formats/chunks) showed how PNG wraps data in chunks checked with a CRC-32, and [parse a PNG yourself](#formats/parse) walked those chunks to reach the `IDAT` bytes. Inside `IDAT` sits a [zlib-wrapped DEFLATE stream](#codes/lz), which finds repeated byte sequences and gives frequent bytes shorter codes. Raw raster pixels rarely repeat cleanly across smooth gradients, so PNG adds a reversible **row filter** before compression.'),
    P('Under filter method `0`, each scanline begins with a single filter-type byte chosen for that row. Filtering runs on raw bytes modulo 256, stepping left by the number of bytes per pixel (rounded up to 1); bytes left of the first pixel or above the first row count as zero. Subtracting a good prediction turns a steady slope into tiny near-zero residuals, which DEFLATE packs tightly. All five filters are lossless: the decoder adds the same prediction back to recover every original byte.'),
    P('A row filter is like logging staircase heights by recording only the step from the stair beside it: instead of recording steadily climbing heights, you write a repeated small rise, which shrinks tightly and rebuilds the exact steps.'),
    ASCII('''
  Filter neighbours
  ┌───┬───┐
  │ c │ b │  b = above
  ├───┼───┤  a = left
  │ a │ x │  c = up-left
  └───┴───┘  x = current

  1-byte filter before each scanline
    '''),
    TABLE(['Byte', 'Name', 'Predictor', 'Best suited for'],
          [['0', 'None', '`0` (raw bytes unchanged)', 'flat drawings and indexed palettes'],
           ['1', 'Sub', '`a` (left)', 'horizontal gradients'],
           ['2', 'Up', '`b` (above)', 'vertical gradients'],
           ['3', 'Average', '`floor((a + b) / 2)`', 'smooth 2D blends'],
           ['4', 'Paeth', 'nearest of `a`, `b`, `c` to `a + b - c`', 'photographs and sloped edges']],
          title='PNG row filters (filter method 0)'),
    P('The Paeth predictor breaks ties in the fixed order `a`, `b`, then `c`, and encoders may pick a different filter for each row. Flat drawings behave differently from smooth gradients: when large patches share identical pixel bytes, DEFLATE already matches them directly, so `None` can beat every predictor.'),
    TABLE(['Type', 'Interpretation', 'Allowed bit depths', '`PLTE`', '`tRNS`'],
          [['0', 'Greyscale', '1, 2, 4, 8, 16', 'forbidden', '1 grey value'],
           ['2', 'Truecolour (RGB)', '8, 16', 'optional hint', '1 RGB colour'],
           ['3', 'Indexed-colour', '1, 2, 4, 8', 'required (1 to 256 RGB)', 'alpha per entry'],
           ['4', 'Greyscale + alpha', '8, 16', 'forbidden', 'forbidden'],
           ['6', 'Truecolour + alpha', '8, 16', 'optional hint', 'forbidden']],
          title='PNG colour types, bit depths and palette rules'),
    P('In `IHDR`, **bit depth** is the bits per sample, or per palette index for type 3, not the total bits per pixel. A **palette** (`PLTE`) stores up to 256 eight-bit RGB triplets, so repeated colours shrink to short indices. For transparency, PNG stores **unpremultiplied alpha**: colour samples are never multiplied by opacity, zero means transparent, and gamma is never applied to alpha. Without a full alpha channel, the optional `tRNS` chunk gives per-entry alpha for type 3 or a single transparent value for types 0 and 2.'),
    P('To show a rough preview before the download finishes, PNG supports **Adam7** (interlace method 1). It splits an image into seven passes over a repeating 8 × 8 tile. Each pass is filtered as its own smaller image, which slightly expands most files, and tiny images skip empty passes with no filter byte. By contrast, a [progressive JPEG](#images/baseline-and-progressive) sends coarse-to-fine pattern scans of the whole picture rather than subsets of pixels.'),
    ASCII('''
  Adam7 pass (8 × 8 tile)
  1 6 4 6 2 6 4 6   pass 1: 1/64
  7 7 7 7 7 7 7 7   pass 2: +1/64
  5 6 5 6 5 6 5 6   pass 3: +2/64
  7 7 7 7 7 7 7 7   pass 4: +4/64
  3 6 4 6 3 6 4 6   pass 5: +8/64
  7 7 7 7 7 7 7 7   pass 6: +16/64
  5 6 5 6 5 6 5 6   pass 7: +32/64
  7 7 7 7 7 7 7 7   (64/64 done)
    '''),
    P('PNG was designed as a patent-free replacement for GIF, whose little-endian layout appears in [Real files, byte by byte](#formats/anatomy). Each GIF frame is limited to a palette of at most 256 colours, 1-bit transparency (one transparent index) and LZW, a lossless method that builds a dictionary of repeated sequences. PNG swaps LZW for DEFLATE, supports full truecolour and smooth alpha, and its third edition (June 2025) includes APNG chunks for lossless animation ([Which image format, and why](#images/which-format)).'),
    RUN('''import zlib

def paeth(a, b, c):
    # Closest neighbour to a + b - c; ties go a, b, then c.
    p = a + b - c
    da, db, dc = abs(p - a), abs(p - b), abs(p - c)
    return a if da <= db and da <= dc else (b if db <= dc else c)

def filtered_size(rows, f):
    out, prev = bytearray(), bytes(len(rows[0]))
    for row in rows:
        out.append(f)
        for i, v in enumerate(row):
            left = row[i - 3] if i >= 3 else 0
            up, ul = prev[i], (prev[i - 3] if i >= 3 else 0)
            pred = (0, left, up, (left + up) // 2, paeth(left, up, ul))[f]
            out.append((v - pred) & 255)
        prev = row
    return len(zlib.compress(bytes(out), 9))

def make_gradient(n=64):
    # Smooth colour ramp with light grain.
    def px(x, y):
        return ((40 + 3*x + (x*13 ^ y*7) % 5) & 255,
                (70 + 2*y + (x*5 ^ y*11) % 5) & 255,
                (200 - x - y + (x*3 ^ y*17) % 5) & 255)
    return [bytes(v for x in range(n) for v in px(x, y)) for y in range(n)]

def make_drawing(n=64):
    # Geometric shapes with flat colour areas.
    def px(x, y):
        if 12 <= x < 52 and 12 <= y < 52:
            return (30, 110, 220) if x < y else (245, 200, 60)
        return (255, 255, 255) if y < 32 else (220, 225, 230)
    return [bytes(v for x in range(n) for v in px(x, y)) for y in range(n)]

names = ('None', 'Sub', 'Up', 'Avg', 'Paeth')
for label, img in (('gradient+grain', make_gradient()),
                   ('flat drawing', make_drawing())):
    sizes = ' '.join(f'{k}={filtered_size(img, i)}' for i, k in enumerate(names))
    print(f'{label:14} {sizes}')''',
        out='gradient+grain None=11394 Sub=5671 Up=5781 Avg=6034 Paeth=5751\nflat drawing   None=231 Sub=261 Up=281 Avg=310 Paeth=291'),
    P('On the gradient with grain, `Sub` drops the size from 11,394 to 5,671 bytes, while `None` wins the flat drawing at 231 bytes. Remove the grain terms in `make_gradient` to watch `Paeth` (86 bytes) beat `Sub` (284). The exact byte counts can differ slightly with another zlib build, though the ordering stays the same. On the drawn desk from the JPEG lab (`desk-baseline.jpg`), `Paeth` drops RGB `IDAT` size from 42,495 to 32,984 bytes (22% smaller).'),

    H2('Inside a JPEG', 'jpeg'),
    P('''PNG loses nothing, which keeps screenshots and drawings razor sharp, but leaves a detailed photograph large because noisy pixels resist exact compression. JPEG (1992) trades exact fidelity for far smaller files by using two facts about eyes: we see detail in brightness far better than in colour, and we barely notice fine, busy detail. So an encoder makes six moves. Two of them can throw data away: shrinking the colour, and rounding after the division:'''),
    ASCII('''
      RGB pixels
      ──▶ ⟪c:YCbCr⟫                 split brightness (Y) from colour (Cb, Cr)
      ──▶ ⟪c:4:2:0⟫                 keep colour at half width and half height: a quarter of it
      ──▶ ⟪c:8 × 8 blocks⟫          cut each plane into blocks of 64 numbers
      ──▶ ⟪y:DCT⟫                   rewrite each block as 64 pattern weights: nothing lost yet
      ──▶ ⟪r:÷ table, round⟫        divide by the quantisation table and round: the lossy step
      ──▶ ⟪g:zigzag + Huffman⟫      order coarse to fine, code the run of zeros in a few bits
      ──▶ .jpg
    '''),
    P('''The DCT describes each block as a mixture of 64 patterns, from flat to finely chequered, and each weight says how much of one pattern the block holds. The last step in the diagram is [Huffman coding](#codes/huffman): short bit strings for frequent values, which an earlier chapter builds.'''),
    WIDGET('jpegdct', b64=samples.jpegs()['base']),
    P('''Things to try: drag the quality to 5 and the picture breaks into its 8 × 8 blocks; click a block on the edge of the monitor and see how many coefficients survive. Switch to **what was lost**: the errors sit on edges and text, never on flat areas. Switch to **Cb** or **Cr**, then compare 4:2:0 with 4:4:4: halving the colour removes three quarters of the colour numbers, and you can hardly see it.
    That is also why JPEG is the wrong format for screenshots, diagrams and text: sharp edges are exactly what it discards, and PNG keeps every pixel.'''),
    H3('Baseline and progressive', 'baseline-and-progressive'),
    P('''A **baseline** JPEG stores each block completely, left to right, top to bottom. A **progressive** JPEG stores the picture in several **scans**: first the average colour of every block (the DC coefficient), then the coarsest patterns, then finer ones, then extra bits of precision. On a slow connection it appears blurry at once and sharpens, instead of arriving one strip at a time. Here your browser decodes both files after receiving only part of them:'''),
    WIDGET('jpegscans', prog=samples.jpegs()['prog'], base=samples.jpegs()['base']),

    H2('HEIC and AVIF: a photo as items in boxes', 'heic'),
    P('''Unlike [JPEG](#images/jpeg), which streams its tables and compressed image from start to finish, a modern phone photo is often a **container of items**. **HEIF** (High Efficiency Image File Format) reuses the same [ISO Base Media File Format boxes](#formats/chunks) as MP4: a 4-byte big-endian size, a 4-letter type, and bytes inside. That lets one file hold a main picture, a thumbnail, a depth map, an alpha layer or a grid of tiles side by side, plus an Exif metadata item as described in an earlier chapter's [metadata section](#formats/metadata).'''),
    P('''The file starts with an `ftyp` box declaring its **brands**, 4-letter codes saying which rules the file follows. A photo encoded with **HEVC** (H.265) uses `heic` (8-bit, 4:2:0) or `heix` (10-bit or wider chroma) and is called **HEIC**. Apple describes HEIC as the default image format for Apple devices, and introduced HEIF/HEVC capture in iOS 11 under **High Efficiency** (choosing **Most Compatible** saves JPEG). A photo encoded with **AV1** uses `avif` and is called **AVIF**. Both list `mif1` among their compatible brands to mark a still-image HEIF container.'''),
    P('''Next comes `meta`, a container box with 4 extra version-and-flags bytes before its children. Inside `meta`, `hdlr` declares handler type `pict` (still picture), not a video track. Then `pitm` names the **primary item** ID to show first, and `iinf` (holding `infe` entries) gives each item's type and name. Properties live in `iprp`: `ipco` lists size (`ispe`), bit depth (`pixi`), codec setup and colour (`colr`), while `ipma` links those properties to item IDs. Finally, `iref` links derived items to their sources, and `iloc` gives each item's byte offset and length inside `mdat` (or, for a small derived item such as a `grid`, inside `idat`).'''),
    P('''A typical iPhone HEIC photo uses those links for tiling: the primary item is normally a **`grid`** item, its separate tiles are **`hvc1`** items, and **`iref`** (`dimg`) links the grid to the tiles. The lab below opens a much simpler single-item **AVIF** file: it has only one coded item (`av01`), so there is no `grid`, `iref` or `idat` box.'''),
    P('''Where HEIC and AVIF differ is the codec layer, licensing and browser support. HEIC stores HEVC video coding (`hvc1`, configuration box `hvcC`), which involves several patent holders and pools. Safari has displayed HEIC since version 17 (WWDC 2023), while Chrome, Edge and Firefox still do not render it natively as of December 2026. AVIF stores AV1 video coding (`av01`, configuration box `av1C`), published under a royalty-free patent licence by the Alliance for Open Media (with conditions) and supported across Chrome, Edge, Firefox and Safari.'''),
    P('''The next chapter introduces the codecs themselves: [Video](#video/codecs) covers H.265/HEVC and AV1, plus patent licensing statements for H.264 and AV1, while [containers](#video/containers) shows how MP4 marks tracks with codes such as `hvc1` and `av01`.'''),
    TABLE(['Feature', 'HEIC', 'AVIF'], [
        ['Container and boxes', 'HEIF / ISOBMFF (`ftyp`, `meta`, `mdat`, optional `idat`)', 'Same HEIF / ISOBMFF (`ftyp`, `meta`, `mdat`, optional `idat`)'],
        ['Primary image pointer', '`pitm`, `iinf`/`infe`, `iprp`, `iref` (`dimg` for grids), `iloc`', 'Same (`pitm`, `iinf`/`infe`, `iprp`, `iref`, `iloc`)'],
        ['Common extensions and brands', '`.heic` / `.hif` (`heic`, `heix`, `mif1`)', '`.avif` (`avif`, `mif1`)'],
        ['Image codec and item type', 'HEVC / H.265 (`hvc1`); typical iPhone primary is `grid` of `hvc1` tiles', 'AV1 (`av01`); our sample has one `av01` item'],
        ['Codec configuration box', '`hvcC`', '`av1C`'],
        ['Extra items (tiles, Exif)', 'Supported (`grid`, `iref`, Exif item)', 'Supported (`grid`, `iref`, Exif item)'],
        ['Patent and browser note', 'Several patent holders and pools; Safari 17+ only (not Chrome, Edge or Firefox as of Dec 2026)', 'Royalty-free AOM patent licence (with conditions); Chrome, Edge, Firefox and Safari'],
    ], 'HEIC and AVIF: what they share and where they differ'),
    P('''A JPEG is a single postcard with the picture on the front and a note on the back. A HEIC or AVIF file is a ring binder: the front cover (`ftyp`) names the edition, the contents pages (`meta`) point to each numbered sheet (and note which tiles belong together), and the plastic sleeves (`mdat`) hold the actual pictures.'''),
    ASCII('''
      [ftyp: avif | heic, mif1]
      [meta: hdlr(pict)]
         |- pitm -> primary item (1 av01 in lab; grid in iPhone HEIC)
         |- iinf -> infe (av01 | grid + hvc1 tiles)
         |- iprp -> ipco(ispe, pixi, av1C|hvcC, colr) + ipma
         |- iref -> dimg (links a grid item to its tile items)
         `- iloc -> offset, length (mdat, or idat for grid data)
      [mdat: compressed frame bytes]
    '''),
    WIDGET('fmtanat', samples=samples.samples('avif'), title='Inside an AVIF image (HEIF boxes)',
           sub='A real 632-byte single-item 48 × 32 AVIF built by tools/make_samples.py with Pillow. It shares the HEIF/ISOBMFF box family with HEIC photos (without a tile grid, iref or idat): follow pitm, iinf, iprp and iloc into mdat. Click a byte or a row to inspect it.'),

    H2('Which image format, and why', 'which-format'),
    P('''Between uncompressed pixels, lossless PNG, and lossy JPEG, HEIC and AVIF, the right choice depends on what the picture shows and what you plan to do with it next. Use this table to match each kind of image to the format that keeps what matters without wasting space.'''),
    TABLE(['Picture', 'Use', 'Why'], [
        ['a photograph', 'JPEG, HEIC (iPhone), WebP or AVIF', 'lossy coding hides its losses in natural texture; files are 10 to 20 times smaller than lossless'],
        ['a screenshot, diagram, logo or text', 'PNG (or lossless WebP); SVG for drawings kept as vector', 'lossless: sharp edges and flat colours stay exact; SVG scales cleanly at any size'],
        ['something you will edit again', 'a lossless format', 'every JPEG save rounds again, so the damage builds up'],
        ['an animation', 'a video format, animated WebP or APNG', 'GIF is limited to 256 colours per frame'],
    ], 'Which image format, and why'),

    H2('Common mistakes', 'mistakes'),
    UL('Averaging stored values as if they were light. On most photographs the result is only slightly too dark, so nobody notices until fine detail disappears.',
       'Using Assign where Convert was meant. If the picture changes its colours at that moment, it was the wrong verb, or the old label was wrong.',
       'Deleting the profile together with the private metadata. On an sRGB picture nothing happens, and so the habit survives until the first wide-gamut one.',
       'Darkening a clipped sky and expecting detail. The slider moves the number, and there is only one.',
       'Expecting every `.dng` to be a mosaic. The ending names the container, not what is inside.',
       'Treating HDR capture and HDR display as one thing.'),

    H2('Practice', 'practice'),
    EX('images-ex-light', 'Mix two lights', 'py',
       'Write `mix(a, b)`. `a` and `b` are sRGB values from 0 to 255. Return the sRGB value, a whole number, that gives off the mean of their light. Use the curve in both directions, with its straight part near black.',
       '''
       def light(v):
           c = v / 255
           return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

       def encode(x):
           return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055

       def mix(a, b):
           return round(255 * encode((light(a) + light(b)) / 2))
       ''',
       hints=['Three steps: to light, average, back.', 'The way back has its own limit, 0.0031308, because it starts from light.'],
       starter='''
       def mix(a, b):
           return (a + b) // 2          # averages the numbers, not the light
       ''',
       check='''
       assert mix(0, 255) == 188, mix(0, 255)
       assert mix(0, 0) == 0 and mix(255, 255) == 255, "a colour mixed with itself stays"
       assert mix(100, 200) == 160, mix(100, 200)
       assert mix(0, 20) == 11, "near black the curve is a straight line"
       assert mix(3, 9) == 6, "near black the curve is a straight line"
       assert mix(200, 0) == mix(0, 200) == 146, mix(200, 0)
       ''',
       why='Half the pixels at full light and half at none give half the light, and that is 188. An image library that offers “linear” or “gamma-correct” resizing does exactly this around its averages.'),
    EX('images-ex-demosaic', 'Guess the missing colours', 'py',
       'Write `rgb_at(m, y, x)` for a mosaic `m`, a list of rows. Row 0 begins red, green, and row 1 begins green, blue. The pixel is never on the border. Return `(red, green, blue)`: the measured colour as it is, and each missing one as the mean of its nearest sites, as in [the chapter](#images/colour-filter).',
       '''
       def rgb_at(m, y, x):
           here = m[y][x]
           sides = (m[y - 1][x] + m[y + 1][x] + m[y][x - 1] + m[y][x + 1]) / 4
           corners = (m[y - 1][x - 1] + m[y - 1][x + 1] + m[y + 1][x - 1] + m[y + 1][x + 1]) / 4
           left_right = (m[y][x - 1] + m[y][x + 1]) / 2
           up_down = (m[y - 1][x] + m[y + 1][x]) / 2
           if y % 2 == 0 and x % 2 == 0:            # a red site
               return here, sides, corners
           if y % 2 == 1 and x % 2 == 1:            # a blue site
               return corners, sides, here
           if y % 2 == 0:                           # green, in a row with red
               return left_right, here, up_down
           return up_down, here, left_right         # green, in a row with blue
       ''',
       hints=['`y % 2` and `x % 2` together name one of four kinds of site.', 'A green site in an even row has red on its left and right.'],
       starter='''
       def rgb_at(m, y, x):
           return m[y][x], m[y][x], m[y][x]          # one measurement, used three times
       ''',
       check='''
       stripes = [[255 if x % 2 == 0 else 0 for x in range(8)] for y in range(8)]
       for (y, x), want in {(2, 2): (255, 127.5, 0), (3, 3): (255, 127.5, 0), (2, 3): (255, 0, 0), (3, 2): (255, 255, 0)}.items():
           got = tuple(rgb_at(stripes, y, x))
           assert got == want, f"stripes, row {y}, column {x}: {got} instead of {want}"
       uneven = [[10 * y * y + x * x for x in range(8)] for y in range(8)]
       for (y, x), want in {(2, 2): (44, 49.5, 55), (3, 3): (110, 104.5, 99), (2, 3): (50, 49, 59), (3, 2): (104, 94, 95)}.items():
           got = tuple(rgb_at(uneven, y, x))
           assert got == want, f"uneven picture, row {y}, column {x}: {got} instead of {want}"
       ''',
       why='The stripes come out orange although every measurement was correct. The error is in the guesses, and no exposure and no better lens removes it.'),
    EX('images-ex-merge', 'Merge a bracket', 'py',
       'Write `radiance(values, times, white=1023)` for one pixel. `values[i]` was read with the exposure `times[i]`, and the exposures come in no particular order. Take the longest exposure that did not reach `white`, and return its value divided by `white` and by its exposure. If all of them clipped, return `None`.',
       '''
       def radiance(values, times, white=1023):
           clear = [(t, v) for v, t in zip(values, times) if v < white]
           if not clear:
               return None
           t, v = max(clear)
           return v / white / t
       ''',
       hints=['Throw out what clipped, then look for the longest.', '`max` of a list of pairs compares the first element of each pair.'],
       starter='''
       def radiance(values, times, white=1023):
           return values[0] / white / times[0]       # the first exposure, clipped or not
       ''',
       check='''
       def near(got, want):
           return got is not None and abs(got - want) < 1e-9
       got = radiance([1023, 512, 64], [1, 1/8, 1/64])
       assert near(got, 512 / 1023 * 8), got
       got = radiance([51, 6, 1], [1, 1/8, 1/64])
       assert near(got, 51 / 1023), f"nothing clipped, so the longest exposure counts: {got}"
       got = radiance([1, 51, 6], [1/64, 1, 1/8])
       assert near(got, 51 / 1023), f"the longest exposure need not come first: {got}"
       got = radiance([255, 80], [1, 1/4], white=255)
       assert near(got, 80 / 255 * 4), f"another sensor, another white level: {got}"
       assert radiance([1023, 1023, 1023], [1, 1/8, 1/64]) is None, "all three clipped, so nobody knows"
       ''',
       why='Returning a number for a pixel that clipped everywhere would be a lie that looks like a measurement. `None` lets the next step decide what to do about it.'),
    EX('images-ex-clip', 'The white dress', 'think',
       'In a JPEG a white dress is a flat area of 255. Somebody pulls a slider and lowers it to 200. Where are the folds?',
       'They are not in this file.\nEvery pixel there has the same number, 255, so all of them become 200.\nThe area is now flat grey.',
       hints=['How many different numbers does the area hold before the slider moves, and how many after?'],
       why='A raw file of the same shot may still hold the folds, if only the JPEG’s curve and not the sensor clipped. That is worth a look before you give the photo up.'),
    EX('images-ex-label', 'Dull after the upload', 'think',
       'A picture in Display P3 looks right on your Mac and dull after an upload. What is the probable cause, how do you test it, and which verb repairs the uploaded file?',
       'The service removed the profile, and its P3 numbers are read as sRGB.\nTest: mdls -name kMDItemProfileName FILE, before and after.\nRepair: Assign Display P3. The numbers are right, only the label is missing.',
       hints=['Did the numbers change, or the label?'],
       why='Convert would take the wrong reading for the truth and write it into the numbers. To be safe before the next upload, convert a copy to sRGB: then a lost label does no harm.'),
    EX('images-ex-size', 'Which is larger?', 'think',
       'A sensor has 4032 × 3024 photosites. How many bytes does its picture take as a packed mosaic of 12 bits for each site, and how many as 8-bit RGB, both without compression?',
       '4032 x 3024          = 12,192,768 sites\nraw:  x 12 bits / 8  = 18,289,152 bytes\nRGB:  x 3 bytes      = 36,578,304 bytes',
       hints=['A raw mosaic has one number for each pixel, not three.'],
       why='Three values at 8 bits outweigh one at 12, and two of the three were only guessed. Raw files have the name of being large because they are compared with JPEG, not with uncompressed pixels.'),
    EX('images-ex-logo', 'A shop needs pictures', 'think',
       'A shop wants its logo on a business card and on a banner three metres wide, and a photo of its front for the website. Which kind of file do you ask for in each case, and why?',
       'Logo: vector, one file for both sizes. It is drawn again at each size.\nPhoto: raster, with enough pixels for the largest use. It has no list of shapes.',
       hints=['Which of the two pictures was once drawn, and which was measured?'],
       why='If the designer only sends a PNG of the logo, ask for the file it was exported from. Tracing a raster logo back into shapes is a guess, like demosaicing.'),
    CHECK('images-check', 'Check your understanding',
          Q('A photosite has reached the white level. What does its number mean?', [('This much light or more', True), ('Exactly this much light', False), ('Pure white paint', False)], 'It clipped. How much more light arrived is not in the file.'),
          Q('What does one photosite behind a Bayer filter record?', [('All three colours', False), ('One of three colours', True), ('Only brightness, without any filter', False)], 'The other two are guessed from neighbours.'),
          Q('How much light is the stored sRGB value 128?', [('About 50 % of full light', False), ('About 22 % of full light', True), ('About 5 % of full light', False)], 'The transfer function gives more codes to the shadows. Half the light is 188.'),
          Q('What fixes an RGB colour space?', [('Primaries, white point and transfer function', True), ('Bit depth and file type', False), ('The size of the picture and its profile name', False)], 'Bit depth sets only how fine the steps are.'),
          Q('A file has the wrong profile, and its numbers are right. What do you do?', [('Convert', False), ('Assign', True), ('Remove the profile', False)], 'Assign changes the label and keeps the numbers.'),
          Q('How must a browser treat a picture without a profile?', [('As Display P3', False), ('As the space of the screen', False), ('As sRGB', True)], 'That is why a wide-gamut picture looks dull once its label is gone.'),
          Q('What does bracketing add?', [('Measurements outside the range of one exposure', True), ('A nicer curve', False), ('More pixels', False)], 'The curve comes later and only rearranges what was measured.'),
          Q('What happens when an SVG is enlarged tenfold?', [('Pixels are interpolated', False), ('The file becomes ten times larger', False), ('The shapes are drawn again', True)], 'The file holds instructions, not samples.')),
    CHECK('fmt-heic-check', 'JPEG, HEIC and AVIF check',
          Q('In a HEIF or AVIF file, which box tells a decoder the exact byte offset and length of an item\'s data (inside `mdat`, or `idat` for a small derived item)?',
            [('`iloc` (Item Location)', True), ('`pitm` (Primary Item)', False), ('`ispe` (Image Spatial Extents)', False), ('`ftyp` (File Type)', False)],
            '`iloc` holds the byte offset and length of each item\'s extents inside the file. `pitm` only names which item ID to display first, `ispe` stores pixel width and height, and `ftyp` declares format brands.'),
          Q('If you compare a typical iPhone HEIC photo and our single-item AVIF sample inside a box viewer, what differs?',
            [('The brands, codec item type, config box and image bytes', True), ('AVIF uses PNG chunks while HEIC uses ISO boxes', False), ('Only HEIC can store an `Exif` item or tile grid', False), ('HEIC stores pixels uncompressed inside `ipco`', False)],
            'Both use the same HEIF/ISOBMFF box family (`ftyp`, `meta`, `pitm`, `iinf`, `iprp`, `iloc`, `mdat`). The codec layer and tiling differ: a typical iPhone HEIC photo links `hvc1` tiles to a `grid` primary via `iref` (`dimg`) with `hvcC`, while our AVIF sample has one `av01` item with `av1C`.'),
          Q('In `ipma`, an item property link can set its high bit (`0x80`) to mark a property as essential. What does that mean for a reader?',
            [('The reader must understand that property (such as `av1C`) to decode the item safely', True), ('The item is a hidden thumbnail', False), ('The file contains unencrypted camera GPS tags', False), ('The bytes in `mdat` are stored little-endian', False)],
            'Marking a property essential tells decoders not to ignore it, unlike an optional descriptive property. Hidden items are flagged elsewhere, GPS metadata lives in an Exif item, and ISO box sizes are big-endian.'),
          Q('Which step of JPEG compression actually loses information?',
            [('Converting RGB to YCbCr', False), ('The DCT', False), ('Dividing the DCT coefficients by the quantisation table and rounding', True), ('Huffman coding', False)],
            'The DCT only re-expresses 64 pixels as 64 pattern weights, and Huffman coding is lossless. Rounding after division is where detail goes, most of all for the fine patterns, which have the biggest divisors. (Shrinking the colour planes to 4:2:0 also discards data, but it is optional.)')),
    CHECK('fmt-png-check', 'Inside a PNG check',
          Q('Why do PNG row filters shrink the gradient with grain sharply, yet leave the flat drawing smallest with `None`?',
            [('Smooth slopes turn into small residuals; flat patches already repeat', True),
             ('Filters drop tiny colour steps that human eyes do not normally notice', False),
             ('Setting filter byte 0 switches off zlib compression inside `IDAT` data', False),
             ('Paeth replaces raw RGB pixels with indices into a shared `PLTE` table', False)],
            'Subtracting neighbours turns smooth slopes into small near-zero residuals for DEFLATE, while on flat shapes LZ77 already matches identical pixel triples directly.'),
          Q('Which PNG configuration is valid according to the specification?',
            [('Indexed (type 3) at 4-bit depth, with both `PLTE` and `tRNS` chunks', True),
             ('Truecolour + alpha (type 6) at 8-bit depth, with a `tRNS` chunk', False),
             ('Greyscale (type 0) at 8-bit depth, with a required `PLTE` chunk', False),
             ('Indexed (type 3) at 16-bit depth, with a 256-entry `PLTE` chunk', False)],
            'Type 3 allows bit depths 1, 2, 4 and 8, requires `PLTE`, and accepts `tRNS` for per-entry alpha values.'),
          Q('How does an Adam7 interlaced PNG differ from a progressive JPEG?',
            [('Adam7 sends pixels in seven passes; JPEG refines pattern weights', True),
             ('Adam7 limits each image frame to 256 palette colours like a GIF', False),
             ('Adam7 premultiplies colours by alpha to speed up blurring steps', False),
             ('Adam7 drops odd rows on slow links to shrink the final PNG file', False)],
            'Both show a preview early, but PNG sends subsets of pixels over an 8 × 8 tile and stays lossless, while progressive JPEG refines DCT pattern weights.')),
    PROJECT('images-project', 'Develop a raw photograph yourself', 'core', 90, ['struct', 'DNG', 'demosaicing', 'PNG'],
            P('You get a raw file, and you write the program that turns it into a picture. You need Python 3 and nothing else: no camera and no image library. The file comes from a made-up camera, 64 pixels wide and 48 high. It shows four grey patches, four coloured ones and a strip of one-pixel stripes. Because the scene is known, you can check every number.'),
            WIDGET('wavedl', title='Files for the project', about='The raw file and the frame of your program. Do not open the picture in another program yet.', files=[RAW, shipped('develop.py')]),
            H3('Collect'),
            P('Put both files into a folder of their own, open a terminal there and compare the hash with the one beside the download:'),
            SH('shasum -a 256 paper.dng'),
            P('Then start the program. It says what to write next. This is what it printed on Linux:'),
            TERM(sample=False, code='''
            $ python3 develop.py paper.dng
            6590 bytes
            next: write read_tags()
            '''),
            P('`develop.py` already holds the matrices, a function `inverse()`, the function `filter_at(x, y)` and one that reads the mosaic. Seven functions are marked TODO.'),
            H3('Read the tags'),
            P('A little-endian TIFF file, and so this DNG, begins with the four bytes `II*\\0`. The next four say where the **directory** starts. The directory is a number of two bytes, which counts the entries, and then the entries, 12 bytes each:'),
            ASCII('''
             ┌─────────┬─────────┬───────────────┬───────────────┐
             │ ⟪m:tag⟫     │ ⟪m:type⟫    │ ⟪m:how many⟫      │ ⟪m:value⟫         │
             └─────────┴─────────┴───────────────┴───────────────┘
               ⟪d:2 bytes   2 bytes      4 bytes         4 bytes⟫
            '''),
            P('If all the values together need more than four bytes, the last field holds the place in the file where they stand. The type says how to read them:'),
            TABLE(['Type', 'One value is', 'In `struct`'], [
                ['1', 'a byte', '`B`'],
                ['2', 'a character of a text', 'keep the bytes'],
                ['3', '2 bytes', '`H`'],
                ['4', '4 bytes', '`I`'],
                ['5', 'a fraction: two times 4 bytes, above and below the line', '`II`'],
                ['10', 'the same with a sign', '`ii`'],
            ]),
            P('Write `read_tags(data)`. It returns a dictionary from tag number to value: a tuple of numbers, also when there is only one, or bytes for a text. `struct.unpack_from("<HHI", data, place)` reads three numbers at a place; [struct](#formats/struct) explains the letters. You are right when the program prints 24 tags, with `(64,)` for 256 and `(0.5, 1.0, 0.625)` for 50728.'),
            H3('Develop the picture'),
            P('Write the next five functions one after the other. After each, the program prints what the grey and the red patch have become, so that you can compare before you go on.'),
            UL('`black_level`: `(v - black) / (white - black)`, and nothing below 0.',
               '`balance`: divide by `neutral[filter_at(x, y)]`, and nothing above 1.',
               '`demosaic`: keep the measured colour. For each missing one take the mean of the sides that have it, or else of the corners. Use only neighbours inside the picture: at the border there are fewer.',
               '`to_srgb`: `times(color_matrix, SRGB_TO_XYZ)` leads from linear sRGB through XYZ to raw camera values. Divide each of its rows by the neutral value of that colour, and it leads to balanced camera values. Your pixels need the opposite direction, and `inverse()` gives it. Each new value is then a row of the result times the pixel, added up.',
               '`curve`: limit to 0 and 1, apply the sRGB curve, multiply by 255 and round.'),
            TERM(sample=False, code='''
            raw           grey 150 237 172  red 239 132 90
            black level   grey 0.090 0.180 0.113  red 0.182 0.071 0.027
            balance       grey 0.179 0.180 0.180  red 0.365 0.071 0.043
            demosaic      grey 0.179 0.180 0.180  red 0.365 0.071 0.043
            matrix        grey 0.179 0.181 0.180  red 0.449 0.030 0.020
            curve         grey 117 118 118  red 179 48 39
            '''),
            P('The matrix step is a shortcut that suits this file. A real camera’s file can carry further matrices, which your program ignores. It also cannot read ProRAW, which is no mosaic.'),
            P('Last, `write_png`. A PNG is the eight bytes `\\x89PNG\\r\\n\\x1a\\n` and then chunks, and `chunk(name, body)` builds one. You need four:'),
            UL('`IHDR`: `struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)`, which means 8 bits and RGB.',
               '`sRGB`: the single byte 0. This is the label from [the section on profiles](#images/profiles).',
               '`IDAT`: all rows, each with a byte 0 in front of its pixels, through `zlib.compress`.',
               '`IEND`: empty.'),
            H3('Check the patches'),
            P('Open `developed.png`, then compare numbers. Places are column and row, counted from 0 at the top left. Every value should agree within 1.'),
            TABLE(['Patch', 'Place', 'Value'], [
                ['white', '(8, 8)', '(244, 243, 243)'],
                ['grey', '(24, 8)', '(117, 118, 118)'],
                ['darker grey', '(40, 8)', '(63, 63, 63)'],
                ['darkest', '(56, 8)', '(40, 38, 39)'],
                ['red', '(8, 24)', '(179, 48, 39)'],
                ['green', '(24, 24)', '(64, 160, 69)'],
                ['blue', '(40, 24)', '(39, 64, 169)'],
                ['yellow', '(56, 24)', '(225, 196, 49)'],
            ]),
            P('In the scene, the lower strip is black and white. In your picture (20, 40) reads (255, 180, 0), its neighbour (21, 40) reads (255, 0, 0), and (20, 41) below reads (249, 255, 0). The second of them is black in the scene. Away from the border the strip averages about (254, 154, 0). Write down in one sentence why, and which of your functions made that colour.'),
            H3('Find the missing step'),
            P('Four other people wrote the same program, and each left out exactly one of black level, white balance, matrix and curve. These are their patches:'),
            TABLE(['Program', 'Grey', 'Red'], [
                ['A', '(74, 125, 85)', '(128, 70, 17)'],
                ['B', '(46, 46, 46)', '(115, 8, 5)'],
                ['C', '(117, 118, 118)', '(163, 75, 59)'],
                ['D', '(151, 128, 144)', '(198, 77, 101)'],
            ]),
            P('Decide first, from the numbers alone: is the grey still grey, and is it as bright as it should be? Then prove it. Copy your program, leave out that step in the copy, and compare what it prints. To leave out the black level, take it as 0.'),
            H3('Compare your verdicts'),
            P('Open this step only when your own list is finished.'),
            UL('A has no white balance. Its grey is green, because this camera’s green filter lets the most light through.',
               'B has no curve. Its grey is grey and far too dark: linear numbers are read as stored values.',
               'C has no matrix. Its grey is perfect, and only the coloured patch betrays it: the red is pale.',
               'D takes the black level as 0. Its grey is too bright and leans to magenta, because the floor was multiplied by the gains of red and blue.'),
            P('`make_raw.py` shows how the file was made: the scene as numbers, the made-up camera, and the tags.'),
            WIDGET('wavedl', title='The recipe', about='Run it in an empty folder: python3 make_raw.py. It writes the same paper.dng.', files=[shipped('make_raw.py')]),
            H3('Optional: colour spaces on a Mac'),
            P('No Mac was at hand while this chapter was written, so these commands were not run and no output is shown. The first asks what macOS reads from your picture. The second finds the file name of the Display P3 profile. Put that name into `PROFILE` and convert a copy. Without `--out`, `sips` overwrites the original.'),
            SH('''
            sips -g all developed.png
            ls /System/Library/ColorSync/Profiles | grep P3
            PROFILE="/System/Library/ColorSync/Profiles/NAME"
            sips --matchTo "$PROFILE" developed.png --out developed-p3.png
            '''),
            P('Open both pictures in Preview. Matching should change the numbers and keep the colours. Then try `paper.dng` itself. Preview may refuse a camera it has never heard of. Write down what you see.'),
            H3('Report'),
            P('Hand in the list of tags, your eleven values beside the wanted ones, and one of the four broken programs with its cause. You are finished when the hash is right, every value agrees within 1, and the fault is shown in numbers and explained in a sentence.')),

    H2('See it for real', 'real'),
    P('On a Mac, three commands show the colour side of a picture of your own. None of them was run while this chapter was written.'),
    SH('''
    sips -g all photo.jpg
    mdls -name kMDItemColorSpace -name kMDItemProfileName photo.jpg
    open -a "ColorSync Utility"
    '''),
    P('[sips](#system/ref-desktop) asks the file itself, and [mdls](#files/find) answers from the Spotlight index, which can lag behind. In ColorSync Utility choose Profiles, select one, and pick *Hold for Comparison* from the menu of the plot. The next profile you click is drawn together with the first, as two gamuts.'),
    P('ExifTool reads raw files on any system. These are four of the tags it found in the project’s file, on Linux with version 12.76. It calls the filter pattern `CFAPattern2`, and its 0, 1 and 2 are red, green and blue:'),
    TERM(sample=False, code='''
    $ exiftool -s -CFAPattern2 -BlackLevel -WhiteLevel -AsShotNeutral paper.dng
    CFAPattern2                     : 0 1 1 2
    BlackLevel                      : 64
    WhiteLevel                      : 1023
    AsShotNeutral                   : 0.5 1 0.625
    '''),
    P('Run it on a raw file of your own camera, if it writes any. A ProRAW file has no filter pattern, because it is no longer a mosaic.'),

    H2('Picture files', 'picture-files'),
    P('Use this reference to see how 25 picture and colour formats lay out their bytes. The chapter teaches [PNG](#images/png), [JPEG](#images/jpeg), [HEIC and AVIF](#images/heic) and [how to choose between them](#images/which-format); [TIFF](#posters/explorer-tiff) and [DICOM](#posters/explorer-dicom) also have byte-explorer labs in Format Explorer.'),
    TABLE(('Group', 'Formats', 'What to look for'), [
        ('Everyday', 'PNG, JPEG, GIF, WebP, HEIC, AVIF, SVG, QOI', 'Chunks with CRCs (PNG), marker segments (JPEG), colour-table blocks (GIF), RIFF (WebP), ISO boxes (HEIC, AVIF), XML text (SVG) or compact pixel ops (QOI).'),
        ('Desktop and print', 'BMP, ICO, TIFF, JPEG 2000, PSD, ICC profile', 'Windows bitmap headers and icon directories (BMP, ICO), IFD tag tables (TIFF), JP2 boxes around a codestream (JPEG 2000), `8BPS` layers (PSD) or a 128-byte colour header (ICC).'),
        ('Medicine and maps', 'DICOM, NITF', 'A 128-byte preamble and `DICM` data elements (DICOM), or fixed-width ASCII headers and segment tables (NITF).'),
        ('Games and graphics cards', 'DDS, TGA, PSX TIM', '`DDS ` mipmap headers (DDS), an 18-byte header with raw or RLE pixels (TGA), or PlayStation CLUT and image blocks (PSX TIM).'),
        ('From the past', 'PCX, DCX, PIF, WMF, XWD, GIMP brush', 'RLE scan lines and page tables (PCX, DCX, PIF), GDI drawing records (WMF), X11 dumps (XWD) or big-endian pixel stamps (GIMP brush).'),
    ]),
    SHELF('images#picture-files', 'Choose a format to inspect its bytes, or compare a file from your computer.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 28 December 2026:'),
    UL('[EMVA 1288, release 4.0](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf): how a sensor turns light into numbers',
       '[CSS Color Module Level 4](https://www.w3.org/TR/css-color-4/), W3C: the curve and matrices of sRGB and Display P3, and pictures without a profile',
       '[BT.2020](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf), ITU-R: its primaries',
       '[ICC.1:2022](https://archive.color.org/specification/ICC.1-2022-05.pdf) and [PNG, third edition](https://www.w3.org/TR/png-3/): profiles and colour chunks',
       '[Library of Congress on DNG](https://www.loc.gov/preservation/digital/formats/fdd/fdd000188.shtml) and [ExifTool’s list of tags](https://exiftool.org/TagNames/EXIF.html)',
       '[Capture and process ProRAW images](https://developer.apple.com/videos/play/wwdc2021/10160/), Apple; [iPhone HDR settings](https://support.apple.com/guide/iphone/adjust-hdr-camera-settings-iph2cafe2ebc/ios), Apple; [Ultra HDR](https://developer.android.com/media/platform/hdr-image-format), Android: gain maps',
       '[Wyman, Sloan and Shirley](https://jcgt.org/published/0002/02/01/paper.pdf) (2013): the outline of the chromaticity diagram in the lab'),
    P('Light became numbers, the numbers became colours and compressed files, and now you can pick the right image format. Next: [Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.'),
]

terms = [
    ('photosite', 'one light meter of a camera’s sensor; it counts electrons freed by light'),
    ('quantum efficiency', 'the share of arriving photons that free an electron in a photosite'),
    ('black level', 'the number a sensor gives in the dark; it is subtracted first'),
    ('white level', 'the largest number a sensor gives; a photosite that reaches it has clipped'),
    ('shot noise', 'the random spread in a count of light, which arrives at random moments'),
    ('Bayer filter', 'the usual mosaic of colour filters on a sensor: half green, a quarter red, a quarter blue'),
    ('demosaicing', 'estimating the two colours that a pixel behind a colour filter did not measure'),
    ('false colour', 'colour that demosaicing invents where detail is as fine as the filter mosaic'),
    ('transfer function', 'the curve between the stored value of a pixel and its light'),
    ('gamma', 'the exponent in a simple transfer function; often used for the whole curve'),
    ('gamut', 'all the colours a device or a colour space can produce'),
    ('white point', 'the colour that a colour space calls white, such as D65'),
    ('colour space', 'primaries, white point and transfer function together, which give RGB numbers their meaning'),
    ('white balance', 'gains for the colour channels that make a grey object come out grey'),
    ('ICC profile', 'a small file or label that says which colours the numbers of a picture mean'),
    ('raw file', 'a file with the numbers of the sensor, before white balance, demosaicing and curve'),
    ('DNG', 'digital negative, a published raw format built on TIFF'),
    ('bracketing', 'photographing one scene with several exposures'),
    ('tone mapping', 'squeezing a wide range of light into the range that a file or screen can show'),
    ('raster graphics', 'a picture stored as a grid of samples'),
    ('vector graphics', 'a picture stored as shapes, which are drawn into a grid when it is shown'),
    ('YCbCr', 'brightness (Y) plus two colour differences (Cb, Cr): how JPEG and video store colour, so the colour can be kept at lower resolution'),
    ('chroma subsampling', 'storing colour at lower resolution than brightness; 4:2:0 keeps one colour sample per 2 × 2 pixels'),
    ('DCT', 'discrete cosine transform: rewrites an 8 × 8 block of pixels as the weights of 64 standard patterns'),
    ('quantisation (JPEG)', 'dividing each DCT weight by a number from a table and rounding: the lossy step of JPEG, set by the quality'),
    ('progressive JPEG', 'a JPEG stored in several scans, coarse to fine, so a partial download shows the whole picture blurred'),
    ('HEIF', 'High Efficiency Image File Format: a still-image container built on ISO Base Media File Format boxes, holding items such as photos, thumbnails, grids and Exif metadata'),
    ('HEIC', 'a HEIF image encoded with HEVC (H.265), using brands such as heic or heix; Apple calls it the default image format for Apple devices'),
    ('AVIF', 'a HEIF image encoded with AV1, using the avif brand and av01 item type'),
    ('ISOBMFF', 'ISO Base Media File Format: the box-based container shared by MP4, MOV, HEIF and AVIF'),
    ('primary item', 'the item ID named in a HEIF or AVIF file\'s pitm box as the main image to display'),
    ('item location', 'the iloc table entry giving each item\'s byte offset and length inside a HEIF or AVIF file'),
    ('row filter', 'a reversible byte-wise prediction applied to each PNG scanline before DEFLATE compression (None, Sub, Up, Average or Paeth)'),
    ('Paeth filter', 'PNG row filter 4, which predicts a byte by picking whichever of left, above or upper-left lies closest to left + above - upper-left'),
    ('indexed colour', 'an image representation (PNG colour type 3 and GIF) where each pixel stores a short index into a colour palette'),
    ('palette', 'a table of RGB colours (up to 256 entries in GIF and PNG PLTE chunks) referenced by pixel indices'),
    ('alpha channel', 'an extra sample per pixel storing opacity from 0 (fully transparent) to its maximum value (fully opaque)'),
    ('unpremultiplied alpha', 'storing a pixel\'s colour samples untouched by its opacity (used by PNG); also called straight or non-associated alpha'),
    ('Adam7', 'PNG\'s 7-pass progressive interlacing pattern over a repeating 8 × 8 tile, sending 1/64 of pixels in the first pass'),
]

CHAPTER = chapter('images', 'Digital Images: From Light to Numbers',
                  'How light becomes numbers, how PNG keeps them lossless and JPEG, HEIC and AVIF compress them, and how to develop a raw file yourself.', 'sound', 185,
                  ['Follow a pixel from photons to number, and say what clipping loses',
                   'Demosaic a Bayer grid, and explain false colour',
                   'Convert between sRGB values and light',
                   'Name a colour space, spot a colour outside its gamut, and tell assign from convert',
                   'Develop a small DNG in Python',
                   'Say what bracketing adds and what tone mapping only rearranges',
                   'Choose between raster and vector',
                   'Explain how PNG keeps pixels lossless and compact (row filters before DEFLATE, colour types with PLTE and tRNS, unpremultiplied alpha, and Adam7 interlacing), and compare PNG with GIF',
                   'Explain how JPEG stores a photo (YCbCr, 8 × 8 blocks, DCT, quantisation)',
                   'Trace how a HEIF/ISOBMFF photo finds its main picture through pitm, iinf/infe, iprp, iref (for tiled grid photos) and iloc, instead of reading straight from a scan header like JPEG',
                   'Explain what HEIC and AVIF share (the ISO box container and item layout) and where they differ (brands, item type, codec configuration box, patent licensing and browser support)',
                   'Choose between lossy and lossless image formats for photos, drawings, editing and animation'],
                  blocks, terms, level='intermediate', part='algo', file='0334-images.gm', needs=['formats', 'sound', 'py-data'],
                  summary=['A sensor counts light between a floor and a ceiling. What reaches the ceiling is lost.',
                           'Filters let each photosite measure one colour. The other two are guessed from its neighbours.',
                           'Stored values have passed through a curve, so averages belong on the light, not on the numbers.',
                           'Three numbers mean a colour only together with a colour space, and a profile names it.',
                           'Developing a raw file is a chain of five steps that you can write yourself.',
                           'PNG stays lossless by predicting each row with a filter before DEFLATE, supports unpremultiplied alpha and Adam7 passes, and handles truecolour and greyscale beyond GIF\'s 256-colour cap.',
                           'JPEG throws data away when it shrinks the colour and when it rounds after dividing the DCT weights.',
                           'HEIC and AVIF wrap compressed photos as items inside ISO boxes; meta points to the picture through pitm, iinf, iprp, iref (for grids) and iloc.'])
