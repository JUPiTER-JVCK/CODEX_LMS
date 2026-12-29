from lib import *
import base64, hashlib
from pathlib import Path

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
    P('A phone does much more. It can merge several exposures, remove noise, sharpen and set a tone, and it writes the result as HEIF or [JPEG](#formats/jpeg). Not every `.dng` is a mosaic, either. Apple’s **ProRAW** is a DNG that has already been demosaiced: it holds three channels for each pixel, stored through a curve that saves bits.'),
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

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 28 December 2026:'),
    UL('[EMVA 1288, release 4.0](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf): how a sensor turns light into numbers',
       '[CSS Color Module Level 4](https://www.w3.org/TR/css-color-4/), W3C: the curve and matrices of sRGB and Display P3, and pictures without a profile',
       '[BT.2020](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf), ITU-R: its primaries',
       '[ICC.1:2022](https://archive.color.org/specification/ICC.1-2022-05.pdf) and [PNG, third edition](https://www.w3.org/TR/png-3/): profiles and colour chunks',
       '[Library of Congress on DNG](https://www.loc.gov/preservation/digital/formats/fdd/fdd000188.shtml) and [ExifTool’s list of tags](https://exiftool.org/TagNames/EXIF.html)',
       '[Capture and process ProRAW images](https://developer.apple.com/videos/play/wwdc2021/10160/), Apple; [iPhone HDR settings](https://support.apple.com/guide/iphone/adjust-hdr-camera-settings-iph2cafe2ebc/ios), Apple; [Ultra HDR](https://developer.android.com/media/platform/hdr-image-format), Android: gain maps',
       '[Wyman, Sloan and Shirley](https://jcgt.org/published/0002/02/01/paper.pdf) (2013): the outline of the chromaticity diagram in the lab'),
    P('Light became numbers, and the numbers became colours again. Next: [Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.'),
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
]

CHAPTER = chapter('images', 'Digital Images: From Light to Numbers',
                  'How light becomes numbers, and how to develop a raw file yourself.', 'sound', 135,
                  ['Follow a pixel from photons to number, and say what clipping loses',
                   'Demosaic a Bayer grid, and explain false colour',
                   'Convert between sRGB values and light',
                   'Name a colour space, spot a colour outside its gamut, and tell assign from convert',
                   'Develop a small DNG in Python',
                   'Say what bracketing adds and what tone mapping only rearranges',
                   'Choose between raster and vector'],
                  blocks, terms, level='intermediate', part='algo', file='0334-images.gm', needs=['formats', 'sound', 'py-data'],
                  summary=['A sensor counts light between a floor and a ceiling. What reaches the ceiling is lost.',
                           'Filters let each photosite measure one colour. The other two are guessed from its neighbours.',
                           'Stored values have passed through a curve, so averages belong on the light, not on the numbers.',
                           'Three numbers mean a colour only together with a colour space, and a profile names it.',
                           'Developing a raw file is a chain of five steps that you can write yourself.'])
