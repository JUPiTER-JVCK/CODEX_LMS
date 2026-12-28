# Research brief: Digital Images: From Light to Numbers

Job R2. Sources read **28 December 2026**. **[TESTED]** means `images-checks.py` computes it, or a run on the Linux research machine showed it. No Mac and no camera was used: every Mac step is **NOT RUN**.

## 1. Identity

| Field | Value |
| --- | --- |
| Chapter ID | `images` |
| Title | Digital Images: From Light to Numbers |
| Part | `algo`, `file='0334-images.gm'`, `after='sound'` |
| Needs | `formats`, `sound`, `py-data` |
| Level | intermediate |
| Time | **125 minutes**; project 90 minutes outside it |

Subtitle: how light becomes numbers, and how to develop a raw file yourself.

### Study time, by the formula in `tools/restructure.py`

`words/200 + code lines/6 + 0.5 × runnables + 5 × labs + 12 × Python + 5 × thinking + 1 × question`, rounded to fives.

Words: those drafted in section 4 (without Claims and Picture) plus named additions. Lines and run blocks: those printed in section 4.

| Section | Drafted | Still to write (words) | Words | Lines | Run | Labs | Minutes |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Opening | 74 | how the chapter's steps join `formats` and `sound` (76) | 150 | 0 | 0 | 0 | 0.750 |
| `sensor` | 219 | reading the program's output (60), lab lead-in and tries (70), bit depth as levels (40) | 389 | 4 | 1 | 1 | 8.112 |
| `colour-filter` | 251 | one red site worked with numbers (90), lab (70) | 411 | 4 | 0 | 1 | 7.722 |
| `transfer` | 231 | 0 and 255 averaged step by step (80), lab (70), shadow banding (40) | 421 | 6 | 1 | 1 | 8.605 |
| `gamut` | 303 | sRGB red converted step by step (90), reading the diagram (80), white balance worked (50) | 523 | 7 | 2 | 1 | 9.782 |
| `profiles` | 257 | header fields table (80), lab (70) | 407 | 0 | 0 | 1 | 7.035 |
| `raw` | 188 | the five steps explained (120), lab (60), the supplied file's tags (60) | 428 | 6 | 1 | 1 | 8.640 |
| `hdr-photo` | 251 | Reinhard worked for two values (70), lab (70) | 391 | 0 | 0 | 1 | 6.955 |
| `raster-vector` | 99 | which to use, with examples (80), bytes of a 1920 × 1080 raster (40) | 219 | 4 | 1 | 0 | 2.262 |
| Mistakes, real, terms | 138 | why each mistake happens (90), what each command shows (60) | 288 | 3 | 0 | 0 | 1.940 |
| **Sections** | | | **3,627** | **34** | **6** | **7** | **61.8** |

Practice: 3 Python (36) + 4 thinking (20) + 8 questions (8) = 64. Total 61.8 + 64 = 125.8, shown as **125**.

## 2. Already in the book

| Home | What it teaches | What `images` does |
| --- | --- | --- |
| [formats#numbers](#formats/numbers) | an image is a grid of numbers; PPM | links, starts from the grid |
| [formats#jpeg](#formats/jpeg) | YCbCr, 4:2:0, DCT, lossy against PNG | one sentence at the end of the raw pipeline |
| [formats#metadata](#formats/metadata) | Exif, XMP, GPS, thumbnails, tag directories (`IFD`) | links; adds the colour profile |
| [formats#chunks](#formats/chunks) | PNG chunks | links for `cICP`, `iCCP`, `sRGB` |
| [hack-osint#leaks](#hack-osint/leaks) | `exiftool -all=` before sharing | lead adds a link |
| [system#ref-desktop](#system/ref-desktop), [files#find](#files/find) | cards `cmd-sips`, `cmd-mdls` | links; no second card |
| [formats#anatomy](#formats/anatomy), [codes#lossy](#codes/lossy) | PNG, BMP bytes; lossy coding | links |
| [opencv#pixels](#opencv/pixels) onwards | coordinates, greyscale weights, filters | links; white balance and transfer get their home here |
| [opencv#image-resampling](#opencv/image-resampling) | resampling, bilinear interpolation, aliasing of a shrunk picture | links, teaches none |
| [hdmi#chroma](#hdmi/chroma) | chroma subsampling, HDR10, HDR10+, Dolby Vision, PQ, HLG | links; keeps out of HDR video |
| [hdmi#panels](#hdmi/panels), [hdmi#edid](#hdmi/edid) | LCD, OLED, EDID | links |
| [xml#svg](#xml/svg) | SVG syntax and scripting | links; adds only raster against vector |
| [pr-poster#draw](#pr-poster/draw) | a program writes SVG | not linked: `xml#svg` is enough here |
| [html#images](#html/images) | `<img>`, `alt`, `srcset` | nothing repeated |
| [css#colours](#css/colours) | CSS colour syntax | explains the gamut it mentions |
| `sound#bits`, `#aliasing`, `#pcm` | quantisation, clipping (its term), aliasing, G.711's uneven steps | applies them to a grid, links |

**`images` becomes the home of:** gamma and transfer functions (still pictures), gamut, white point and white balance, colour spaces and profiles, demosaicing, raw development, tone mapping and exposure bracketing, raster against vector. `hdmi` stays the home of PQ, HLG, HDR video, chroma subsampling and EDID; `formats` of JPEG and metadata.

**Neighbours, one sentence each, not linked:** video (frames, codecs), screens (how pixels make light and how dense they are; `hdmi#panels` may be linked), circuits (the photodiode). Add those links later.

## 3. After this chapter the reader can

- Follow a pixel from photons to number, and say what clipping loses.
- Demosaic a Bayer grid and explain false colour.
- Convert between sRGB values and light.
- Name a colour space, spot an out-of-gamut colour, and tell assign from convert.
- Develop a small DNG in Python.
- Say what bracketing adds and tone mapping only rearranges.
- Choose raster or vector.

## 4. Sections

### Opening (no ID)

**Draft.** [File Formats](#formats/numbers) ended with a picture as a grid of numbers, and [Sound](#sound) measured air into numbers. Two questions were left: where does a picture's grid come from, and what colour is `255 0 0`? A camera's raw file opened by a program that does nothing to it is dark, green and chequered. Nothing is broken. This chapter does, one step at a time, what a phone does before you see the photograph.

**Picture.** Lamp, object, lens, buckets, numbers, screen.

### `sensor`: From light to a grid: the sensor counts

**Draft.** A camera sensor is a grid of photosites. While the shutter is open, photons arrive; some of them free an electron, and the photosite collects these. The share that succeeds is the **quantum efficiency**, and it depends on the wavelength. Afterwards the charge is read out, multiplied by a gain and rounded to a whole number. That is quantisation again, as in [Sound](#sound/bits).

The stored number is close to proportional to the light: twice the light, twice the count above the floor. The floor is the **black level**, what the sensor reads in the dark, and it is not zero. The ceiling is the **white level**. A photosite that reaches it has [clipped](#sound/bits): 1023 means "this much or more", and no later step recovers how much more. A **blown highlight** is a bright part of a photograph, a white sky or dress, that clipped and so shows no detail.

Light itself arrives at random moments. A patch that should give 100 electrons gives about 100, with a spread of √100 = 10; one that should give 10,000 spreads by 100. The second is ten times cleaner. This is **shot noise**, and why dark parts of a photograph are grainy.

```
for light in (0.03, 0.18, 0.50, 0.90):
    for exposure in (1, 4):
        dn = min(1023, 64 + round(800 * light * exposure))
        print(light, exposure, dn)
```

A toy sensor. At exposure 4 the 0.50 and 0.90 patches both print 1023.

**Analogy.** A tray of identical cups in the rain. You measure the water in each; a full cup tells you nothing about the rain after it filled.

**Picture.** Three cups seen from the side: nearly empty (black level line), half full, overflowing, each with its number.

**Claims.** Photons to electrons to digital number through a gain; wavelength-dependent efficiency; linear model [SOURCE 1]. Shot noise is Poisson, variance equals the mean [SOURCE 1]; the two spreads [TESTED]. Dark signal [SOURCE 1]; black and white levels [SOURCE 9]. Toy numbers [TESTED].

### `colour-filter`: One colour per pixel, and the guess for the other two

**Draft.** A photosite counts electrons. It cannot tell which colour of light freed them. So most cameras put a mosaic of red, green and blue filters on the grid, one filter per photosite. Bryce Bayer at Kodak patented the usual arrangement (US 3,971,065, 1976):

```
R G R G
G B G B        half green, a quarter red,
R G R G        a quarter blue
G B G B
```

Green is doubled because the eye takes most of its sense of detail from it. The raw file therefore holds one number per pixel. The other two are estimated from neighbours: **demosaicing**. The plainest method, [bilinear](#opencv/image-resampling), averages the nearest sites of the missing colour. At a red site, green is the mean of the four edge neighbours and blue the mean of the four corners.

On smooth areas the guess is good. On detail as fine as the mosaic it fails. Give it vertical black and white stripes one pixel wide, white on the columns that hold the red filters. Every red site is on white and every blue site on black. The result: red 255, blue 0 everywhere, green between, on average 127.5. **A black and white scene comes out orange.** Shift the stripes by one pixel and it comes out azure blue (0, 127.5, 255). This is **false colour**, the cousin of the aliasing in [Sound](#sound/aliasing) and in [shrinking a picture](#opencv/image-resampling). Better algorithms guess along edges and fail differently; none can know what was not measured.

**Analogy.** A choir where each singer knows only every second or fourth word and fills the rest from the neighbours. Fine for a slow hymn, nonsense for a tongue-twister.

**Picture.** The 4 × 4 mosaic with letters in each square, and one red site with arrows to its eight neighbours.

**Claims.** Mosaic with luminance (green) elements at every other position [SOURCE 2]; twice as many green, for sharpness, and an industry standard [SOURCE 3]. Stripe results [TESTED].

### `transfer`: The stored number is not the amount of light

**Draft.** The sensor counts linearly. Picture files do not. An 8-bit sRGB value passes through a curve, the **transfer function**. To get light (0 to 1) from a stored value `c` (0 to 1):

```
if c <= 0.04045:  light = c / 12.92
else:             light = ((c + 0.055) / 1.055) ** 2.4
```

Value 128 is not half the light: it is 21.6 %. Half the light is stored as 188. Why? Sight notices a step in the dark more readily than the same step in the light. With the curve, 26 of the 256 codes lie below 1 % light; stored linearly, 8 bits would have only 3 there, and shadows would band. The curve spends the codes where they are seen, which means less banding for the same bits. Telephone sound does the same with [G.711](#sound/pcm). People call it **gamma**, after the exponent in the simple form `light = c ** gamma`.

Consequence: arithmetic on stored numbers is not arithmetic on light. Shrink a checkerboard of 0 and 255 by averaging the numbers and you get 128, visibly too dark. Average the light and you get 188. Blur, resize and blend should work on linear values. Brightness from linear red, green and blue is `0.2126 R + 0.7152 G + 0.0722 B`; [OpenCV's greyscale weights](#opencv/light-and-colour) are applied to stored values, a different and cheaper quantity.

The HDR curves PQ and HLG are in [TV and HDMI](#hdmi/chroma).

```
def light(v):
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
print(round(light(128), 3), round(light(188), 3))   # 0.216 0.503
```

**Analogy.** A ruler with fine marks near zero and coarse marks further up. Read the label, not the distance.

**Picture.** A curve from (0, 0) to (255, 100 %), with dotted lines at 128 → 21.6 % and 188 → 50 %.

**Claims.** sRGB curve [SOURCE 4]; the standard itself, IEC 61966-2-1, is sold and was not read. Figures [TESTED]. Encoding before rounding gives fewer banding artefacts at a given depth [SOURCE 8]; The weights for linear light are the second row of the sRGB-to-XYZ matrix [SOURCE 4] (BT.709 [SOURCE 5] uses the same figures on encoded values); OpenCV formula [SOURCE 24].

### `gamut`: Gamut and white point: which red is 255, 0, 0?

**Draft.** Your eye has three kinds of colour receptor, so three numbers can describe a colour; two different mixtures of wavelengths can give the same three and look alike. The CIE's **XYZ** is the reference set of three numbers. Divide out brightness, `x = X/(X+Y+Z)`, `y = Y/(X+Y+Z)`, and every colour becomes a point on a flat **chromaticity diagram**.

A screen mixes three **primaries**, each from nothing to full. All it can mix is its **gamut**: the colours whose three linear values lie from 0 to 1. So `255, 0, 0` means only "the most of this device's red".

On the diagram, the mixtures fill the triangle with the primaries at its corners. It shows colour without brightness. The triangle and the numbers can disagree for that reason: P3's pure blue sits on sRGB's blue corner, the same x, y, but is (0, 0, 1.098) in linear sRGB, brighter than full, so outside.

| Space | Red x, y | Green x, y | Blue x, y | White |
| --- | --- | --- | --- | --- |
| sRGB (same as BT.709) | 0.640, 0.330 | 0.300, 0.600 | 0.150, 0.060 | D65 |
| Display P3 | 0.680, 0.320 | 0.265, 0.690 | 0.150, 0.060 | D65 |
| BT.2020 | 0.708, 0.292 | 0.170, 0.797 | 0.131, 0.046 | D65 |

The **white point** is the colour of all three at full. D65, x 0.3127, y 0.3290, is daylight of about 6500 K. D50, used in print and inside ICC profiles, is warmer. A colour space is three things: primaries, white point, transfer function. Display P3 uses sRGB's curve.

To convert: undo the curve, multiply by a matrix into XYZ, multiply by the other space's matrix back, apply its curve. sRGB pure red is `(234, 51, 35)` in P3. P3 pure red is, in linear sRGB, `(1.225, -0.042, -0.020)`: more than all the red and less than no green. It is **out of gamut**. A converter must clip it or squeeze the whole picture.

**White balance** is the camera's side of the same idea. Under a warm lamp a grey card sends more red than blue. Multiply each channel by a gain so that the card's three numbers match.

```
R, G, B = (v - 64 for v in (150, 237, 172))     # grey card, black level 64
print(round(G / R, 2), 1, round(G / B, 2))      # 2.01 1 1.6
```

```
def encode(v): return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
to_p3 = [(0.8225, 0.1775, 0.0), (0.0332, 0.9668, 0.0), (0.0171, 0.0724, 0.9105)]    # linear sRGB to linear P3
for name, rgb in ("red", (1, 0, 0)), ("green", (0, 1, 0)):
    p3 = [sum(m * v for m, v in zip(row, rgb)) for row in to_p3]
    print(name, [round(255 * encode(v)) for v in p3])
```

**Analogy.** Three tins of paint. You can mix anything between them and nothing purer than a tin, and "one full spoon of red" depends on whose tin.

**Picture.** The diagram with three nested labelled triangles (different line styles) and the D65 dot.

**Claims.** Trichromacy and XYZ [SOURCE 17]. P3 blue in sRGB [TESTED]. Triangle gamut, additivity, white points, D65 about 6504 K [SOURCE 4]. Primaries [SOURCE 4, 5, 6, 18]. P3 by Apple [SOURCE 22]. D50 in ICC [SOURCE 7]. Conversions and gains [TESTED]. "Two mixtures look alike" follows from the integral in [SOURCE 17].

### `profiles`: Colour profiles: the label that travels with the numbers

**Draft.** The numbers do not say which space they are in. A **colour profile** does. The common kind is an **ICC profile**: a small binary file with a 128-byte header (the letters `acsp` stand at byte 36), then a table of tags. A display profile like sRGB's holds the three primaries (`rXYZ`, `gXYZ`, `bXYZ`), a curve per channel (`rTRC` …) and a white point (`wtpt`). It can be embedded in a JPEG, PNG or TIFF file. PNG also has short forms, as [chunks](#formats/chunks): `cICP`, then `iCCP`, then `sRGB`, then `cHRM` with `gAMA`, in that order of priority.

Two verbs that look alike:
- **Assign** changes the label and keeps the numbers. The colours change. Right only when the old label was wrong or missing.
- **Convert** (macOS says *match*) changes the numbers so that the colours stay, as far as the new gamut allows. The **rendering intent** says what to do with the rest: perceptual, media-relative colorimetric, saturation, or ICC-absolute colorimetric.

No label at all? On the web, an untagged picture must be treated as sRGB. So a wide-gamut picture that loses its profile is shown too dull. Stripping [metadata](#formats/metadata) for privacy is good, but `exiftool -all=` removes the profile too. Version 12.76 says so: `ICC_Profile deleted. Image colors may be affected`. For a JPEG, this form keeps the profile and the colour-space tags:

```
exiftool -all= --icc_profile:all -tagsfromfile @ -colorspacetags photo.jpg
```

A page like this one draws its diagrams in sRGB. Your screen may show more, but a lab that wants to work everywhere states out-of-gamut colours in numbers.

**Analogy.** "Oven at 200" on a recipe. Relabel °C as °F and the digits stay while the cake changes; convert it and the digits change while the cake stays.

**Picture.** One box of numbers with two price tags, "assign" swapping the tag, "convert" rewriting the box.

**Claims.** Header, `acsp`, tags, intents, embedding in TIFF and JPEG [SOURCE 7]; in PNG [SOURCE 8]. PNG priority [SOURCE 8]. Assign against match [SOURCE 25]; Preview's Assign [SOURCE 21]. Untagged is sRGB [SOURCE 4]. The `exiftool` form [SOURCE 28, 29]; run on Linux, GPS and artist went and the profile stayed [TESTED].

### `raw`: Raw files: the sensor's numbers and the instructions

**Draft.** A **raw file** keeps the numbers from before the camera made its choices. Makers have their own formats; Adobe's **DNG** (digital negative) is a published one, built on TIFF: numbered **tags**, listed much as in [Exif](#formats/metadata), and the pixel data.

| Tag | Says |
| --- | --- |
| `CFAPattern` | which filter sits where |
| `BlackLevel`, `WhiteLevel` | floor and ceiling |
| `AsShotNeutral` | what a neutral grey looked like: the white balance |
| `ColorMatrix1` | how XYZ maps to this camera's colours |

**Developing** it is a chain. This chapter's own simplified pipeline: subtract black and scale to 0…1; white balance; demosaic; matrix into a standard space; apply the transfer curve. A phone does much more (it can merge frames, sharpen and set a tone) and writes HEIF or [JPEG](#formats/jpeg).

For the supplied file's grey card:

| Stage | R | G | B |
| --- | ---: | ---: | ---: |
| raw | 150 | 237 | 172 |
| minus black 64 | 86 | 173 | 108 |
| ÷ (1023 − 64) | 0.090 | 0.180 | 0.113 |
| white balance | 0.179 | 0.180 | 0.180 |
| matrix | 0.179 | 0.181 | 0.180 |
| sRGB value | 117 | 118 | 118 |

The matrix step is a shortcut: it takes the balanced numbers to be in D65 already. The supplied file is made that way. It is not how a converter treats a real camera's file.

Not every `.dng` is a mosaic. Apple's **ProRAW** is DNG but already demosaiced, three channels, stored through a companding curve.

```
def encode(v): return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
raw, neutral = (150, 237, 172), (0.5, 1.0, 0.625)      # grey card; AsShotNeutral
linear = [(v - 64) / (1023 - 64) for v in raw]
balanced = [v / n for v, n in zip(linear, neutral)]
print(balanced)
print([round(255 * encode(v)) for v in balanced])     # matrix left out: a grey does not need it
```

**Analogy.** Film negative and print: the negative holds what was caught, the print holds what somebody decided.

**Picture.** Five boxes in a row, the grey card's numbers under each.

**Claims.** DNG as a kind of TIFF 6.0, mosaic data, the two levels, a mapping to XYZ [SOURCE 9]. Tag names, numbers and CFA value 32803 [SOURCE 27]. LibRaw takes `AsShotNeutral` as the white balance and `ColorMatrix1` as XYZ to camera [TESTED]. The order of the steps is the chapter's own. ProRAW [SOURCE 10, 11]. Table and program [TESTED]. Merging, sharpening, tone [SOURCE 11]; other makers' raw formats [SOURCE 26]. DNG has further colour tags, such as a second and a forward matrix [SOURCE 27].

### `hdr-photo`: HDR photography: bracket, merge, tone map

**Draft.** A room with a window can span more than one exposure holds: the shadow drowns at the floor or the window clips. **Bracketing** takes several exposures. Five patches with light 0.004, 0.05, 0.6, 4 and 40 (1 fills the sensor at exposure 1):

| Exposure | shadow | wall | face | paper | window |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 51 | 614 | 1023 | 1023 |
| 1/8 | 1 | 6 | 77 | 512 | 1023 |
| 1/64 | 0 | 1 | 10 | 64 | 639 |

**Merging**: for each pixel take the longest exposure that did not clip, and divide by its time. Raw numbers allow this because they are linear; from JPEGs the camera's curve must first be recovered.

The merged picture spans 10,000 to 1. An 8-bit sRGB file cannot: its smallest step above black is 1/3295 of full. **Tone mapping** squeezes it. Dividing by the maximum sends the shadow to 0. A curve such as Reinhard's `L / (1 + L)`, after scaling the scene's log average to 0.18, treats dark values almost linearly and compresses bright ones: the five become 5, 38, 122, 206, 248.

"HDR" names two things. Here: capturing a wide range, often to show it on an ordinary screen. In [TV and HDMI](#hdmi/chroma): showing a wide range on a screen that can. Some phone JPEGs bridge them with a **gain map**, a second image saying how much to brighten each pixel on an HDR screen.

**Analogy.** Three witnesses: one hears whispers, one normal speech, one stands next to the siren. Take each word from the witness who heard it without being deafened.

**Picture.** Three exposure strips, arrows to one merged strip, then a squeezed scale.

**Claims.** iPhone HDR blends several exposures [SOURCE 12]. Merging and response curve [SOURCE 13]. Reinhard equations [SOURCE 14]. Gain map [SOURCE 15]. Table and outputs [TESTED]; the toy scene has no noise.

### `raster-vector`: Raster and vector: a grid or a set of instructions

**Draft.** Everything so far is **raster**: a grid of samples. A **vector** picture stores shapes and draws them into a grid only when shown. `<circle cx="4" cy="4" r="4"/>` is 29 bytes however large it is drawn (to resize it, give its [`<svg>`](#xml/svg) a `viewBox`); 8-bit RGB costs width × height × 3 before compression, 192 bytes at 8 × 8 and 768 at 16 × 16. Enlarging a raster invents values between samples ([resampling](#opencv/image-resampling)); enlarging a vector draws it again. Vector suits logos, diagrams and type. A photograph has no short list of shapes.

```
for n in (8, 16):
    r = n / 2
    for y in range(n):
        print("".join("#" if (x+.5-r)**2 + (y+.5-r)**2 <= r*r else "." for x in range(n)))
```

**Analogy.** A photograph of a knitted scarf against the knitting pattern.

**Picture.** The same circle as an 8 × 8 staircase and as a smooth outline.

**Claims.** SVG describes shapes, images and text [SOURCE 16]; PNG stores raster images [SOURCE 8]. Sizes [TESTED].

### `mistakes`: Common mistakes

- Averaging stored values as if they were light.
- Using Assign where Convert was meant.
- Deleting the profile together with the private metadata.
- Darkening a clipped sky and expecting detail.
- Expecting every `.dng` to be a mosaic.
- Treating HDR capture and HDR display as one thing.

### `real`: See it for real

All **NOT RUN**.

```
sips -g all photo.jpg
mdls -name kMDItemColorSpace -name kMDItemProfileName photo.jpg
open -a "ColorSync Utility"
```

In ColorSync Utility, Profiles and then *Hold for Comparison* overlays two gamuts. There are cards for [`sips`](#system/ref-desktop) and [`mdls`](#files/find); `mdls` answers from the Spotlight index.

**Claims.** `sips` key `all` [SOURCE 19]; ColorSync Utility [SOURCE 20]; the two keys [SOURCE 23, 30].

### In short, terms, what next

Summary: a sensor counts light and clips; filters give one colour per pixel; stored values are curved; numbers need a colour space to mean a colour; developing is a chain you can write. Terms: photosite, black level, demosaicing, transfer function, gamut, white point, ICC profile, raw file, tone mapping, raster, vector. Next: "Something did all that arithmetic. [Inside the Machine](#machine) builds it from one kind of switch."

## 5. Labs

Offline, keyboard, 390 px, light and dark. Swatches carry numbers, triangles a name and line style. All are drawn in sRGB and say so; an out-of-sRGB colour is hatched, labelled and clipped.

| Lab ID (widget) | Evidence | Control changes |
| --- | --- | --- |
| `lab-images-sensor` (`imgsensor`) | four patches (light 0.03, 0.18, 0.50, 0.90): numbers and bars, black and white level lines | exposure 0.25, 1, 2, 4: numbers move and clip |
| `lab-images-mosaic` (`imgmosaic`) | scene, mosaic letters and numbers, result, numbers at a chosen pixel | scene (flat grey, vertical stripes at either shift); nearest or bilinear |
| `lab-images-gamma` (`imggamma`) | curve, stored value, light %, result of mixing two values | value slider; mix a fixed pair (0 and 255, or 32 and 224) by numbers or by light |
| `lab-images-gamut` (`imggamut`) | diagram (no brightness), xy, linear and stored values in the target; **outside** when a linear value is below 0 or above 1, to three decimals | source and target (sRGB or Display P3), colour: red, blue, white |
| `lab-images-profile` (`imgprofile`) | stored numbers, label, resulting xy and swatch | assign P3, convert to P3, strip label, starting at sRGB red |
| `lab-images-develop` (`imgdevelop`) | the supplied mosaic developed; grey, red and white patch numbers at each stage | four switches: black level, white balance, matrix, curve |
| `lab-images-hdr` (`imghdr`) | the exposure table and five output values with swatches | exposure set (one shot or merged); clip, divide by maximum, Reinhard |

The diagram outline: the fit in [SOURCE 17].

### Question, right answer (✓), one message per wrong answer

**Sensor.** A patch of light 0.15 is photographed at exposure 8. Can you tell it from the 0.90 patch?
- ✓ No: 64 + 960 = 1024, above the white level, so both read 1023.
- Yes, 0.15 is a sixth of 0.90. "Only while neither has reached the ceiling. Work out its number."
- Yes, after dividing by 8. "Division cannot undo a ceiling."
- No, both fall below the black level. "Both are far above it."

**Mosaic.** The stripes are turned horizontal, white on the rows that begin with a red filter. What colour do they average after bilinear demosaicing?
- ✓ Orange: red full, blue zero, green between.
- Grey, the scene has none. "The camera does not see the scene, only the mosaic. Where are the blue sites?"
- Blue. "Every blue site sits on a black row."
- Green, there is twice as much of it. "Green sites are split between white and black."

**Gamma.** A checkerboard of red (200, 0, 0) and black is shrunk to one pixel by averaging light. Red value?
- ✓ 146. · 100: "That averages the stored values, not the light." · 200: "Half the pixels give no light." · 74: "That is light 0.289 read directly as a stored value."

**Gamut.** You tried red and blue. A Display P3 photo holds pure green. What happens in an sRGB file?
- ✓ Some channel falls below 0 or above full, so it must be clipped or remapped.
- It stays (0, 255, 0) and looks the same. "Same numbers, other primary, other colour."
- It fits, both spaces have a green. "Find P3's green corner against the sRGB triangle."
- It becomes darker but exact. "Scaling down does not move a point into the triangle."

**Profile.** An sRGB blue (0, 0, 255) is converted to Display P3, stored as (0, 0, 245), and the profile is removed. What do viewers who assume sRGB see?
- ✓ The same blue hue, a little dimmer.
- A greyer blue, as happened with red. "Compare the two blue primaries in the table."
- Exactly the intended blue. "The primary is the same, but 245 is read without the P3 matrix that gave it its brightness."
- A more saturated blue. "Nothing moved the point outwards."

**Develop.** Under a new lamp the grey card reads R 200, G 240, B 130; black is 64. Which gains make it grey?
- ✓ R 1.29, G 1, B 2.67.
- R 1.2, G 1, B 1.85. "Subtract the black level first."
- R 0.77, G 1, B 0.375. "Inverted: the weak channels need more, not less."
- None, raw is already balanced. "Raw is what the filters caught."

**HDR.** Two lamps of light 80 and 200 join the scene. Which extra exposure measures both?
- ✓ 1/256: they read 320 and 799.
- 1/128. "200 / 128 is above 1: the brighter lamp still clips."
- 8. "A longer exposure clips sooner."
- None, Reinhard's curve will separate them. "A curve cannot supply a measurement that was never taken."

## 6. Project: `images-project`, "Develop a raw photograph yourself"

90 minutes, core. Mac with `python3` (standard library only). No camera needed.

**Supplied file.** `paper.dng`, a **synthetic** 64 × 48 raw from a made-up camera: RGGB, black 64, white 1023, 16-bit, uncompressed, neutral (0.5, 1, 0.625). Top: four greys and four colour patches, 16 × 16 each; bottom: one-pixel stripes. The builder's `labs/images/make_raw.py` copies `dng()` from `images-checks.py`, which gives 6,590 bytes, SHA-256 `c75e266eace8b4ab0efc7b6156e9a4b2f7e22b008c24473b487952067e0e4754`. Made by the repository's own script, so no third-party licence. [TESTED] LibRaw 0.22 (through rawpy) opens it and reads the same mosaic, levels, pattern and white balance.

**Steps** (the project's `H3`s):
1. **Collect.** Check the hash.
2. **Read the tags.** Parse the TIFF header and first directory with `struct`; print each tag.
3. **Develop.** Black: `max(0, (v − 64) / 959)`. Balance: divide by the neutral value of that pixel's colour, then `min(1, …)`. Demosaic: mean of the edge neighbours of the wanted colour, else of the corner ones, using only pixels inside the picture. Matrix: multiply `ColorMatrix1` by the sRGB-to-XYZ matrix, divide each row by its neutral value, invert. Curve: clip to 0…1, encode, round. (The matrix step is a shortcut for this file, not how a converter treats a real camera's.) The project text supplies the sRGB-to-XYZ matrix and a 3 × 3 `inverse()`. Write a PNG with `zlib`, with an `sRGB` chunk.
4. **Check patches.** Pixels are (x, y) from the top left. Within 1 of: white (8, 8) → (244, 243, 243), grey (24, 8) → (117, 118, 118), darker grey (40, 8) → (63, 63, 63), darkest (56, 8) → (40, 38, 39), red (8, 24) → (179, 48, 39), green (24, 24) → (64, 160, 69), blue (40, 24) → (39, 64, 169), yellow (56, 24) → (225, 196, 49). Stripes: (20, 40), (21, 40), (20, 41) read (255, 180, 0), (255, 0, 0), (249, 255, 0): orange, red, yellow-green. (21, 40) is black in the scene and comes out pure red. Averaged over the inner stripes the colour is about (254, 154, 0), the orange. [TESTED]
5. **Break it.** Change one step, print the grey and red patches, name the fault. Black level taken as 0 (divisor 1023): grey (151, 128, 144). No balance division: (74, 125, 85). No curve, `round(255 × value)`: (46, 46, 46). No matrix: grey is unchanged; red becomes (163, 75, 59). [TESTED]
6. **On the Mac, not needed for a pass** (NOT RUN). `sips -g all developed.png`. Find the Display P3 profile's file name with `ls /System/Library/ColorSync/Profiles | grep P3`, put it for `NAME`, and convert a copy:
   `sips --matchTo "/System/Library/ColorSync/Profiles/NAME" developed.png --out developed-p3.png` [SOURCE 25]. Without `--out`, `sips` overwrites the original. Open both in Preview: matching should keep the colours. Then try `paper.dng`; Preview may refuse the made-up camera. Record what you see.
7. **Report.** The tags, the patches and stripes, one broken version with its cause.

A ProRAW file is already demosaiced, so this developer does not fit it.

**Pass:** hash checked, patches and stripes within 1, one fault shown in numbers and explained.

## 7. Practice

**Python**
- `images-ex-light`: `mix(a, b)` gives the sRGB value with the mean light of two 8-bit values. Starter `(a+b)//2`. Checks: `mix(0, 255) == 188`, `mix(0, 0) == 0`, `mix(255, 255) == 255`, `mix(100, 200) == 160`.
- `images-ex-demosaic`: `rgb_at(m, y, x)` for an interior RGGB pixel, bilinear. Starter returns the sample three times. Checks on 0/255 stripes white at even columns, as (y, x): (2, 2) → (255, 127.5, 0), (3, 3) → (255, 127.5, 0), (2, 3) → (255, 0, 0), (3, 2) → (255, 255, 0).
- `images-ex-merge`: `radiance(values, times, white=1023)` from the longest unclipped exposure, `None` if all clip. Starter uses the first. Check: `[1023, 512, 64]`, `[1, 1/8, 1/64]` → `512/1023*8`; `[1023, 1023, 1023]` → `None`.

**Thinking**
- `images-ex-clip`: a white dress is flat 255 in a JPEG; a slider lowers it to 200. Where are the folds? *Not recorded; the area is now flat grey.*
- `images-ex-label`: a P3 picture looks dull after an upload. Cause, and a test? *Profile lost; `mdls -name kMDItemProfileName` shows what the file claims. Assign, not convert, repairs it.*
- `images-ex-size`: bytes for 4032 × 3024 as a packed 12-bit mosaic and as 8-bit RGB? *18,289,152 and 36,578,304: three values at 8 bits outweigh one at 12.*
- `images-ex-logo`: logo on a business card and on a banner, plus a photo of the shop. Formats? *Vector for the logo; raster, with enough pixels, for the photo.*

**Checkpoint `images-check`** (✓ right)
1. A photosite at the white level means: ✓ this much light or more / exactly this much.
2. A Bayer pixel records: ✓ one of three colours / all three.
3. Stored sRGB 128 is about: ✓ 22 % of full light / 50 %.
4. A colour space is fixed by: ✓ primaries, white point, transfer function / bit depth and file type.
5. To fix a wrong label, keeping numbers: ✓ Assign / Convert.
6. An untagged web picture is treated as: ✓ sRGB / Display P3.
7. Bracketing adds: ✓ measurements outside one exposure's range / only a nicer curve.
8. Enlarging an SVG tenfold: ✓ draws the shapes again / interpolates pixels.

## 8. Build spec

**Create:** `chapters/ch_images.py`, `src/ws-images.js`, `src/ws-9-art-images.js`, `src/images.add.css`, `data/blocks/images-*.json`, `labs/images/make_raw.py`, `labs/images/develop.py`, `test/images.py`. Ship `paper.dng` through the existing `wavedl` widget.

**New IDs:** sections `sensor`, `colour-filter`, `transfer`, `gamut`, `profiles`, `raw`, `hdr-photo`, `raster-vector`, `mistakes`, `practice`, `real`, `glossary-and-next-steps`; the seven labs; `images-ex-light`, `-demosaic`, `-merge`, `-clip`, `-label`, `-size`, `-logo`; `images-check`; `images-project`.

**Links out:** `formats`, `codes`, `sound`, `hdmi`, `xml`, `opencv`, `css`, `machine`.

**Lead changes** (same commit):
1. `data/placements.json`, merge in:
```json
{"move": {"images": {"part": "algo", "file": "0334", "section": ""}},
 "sections": {"Representing data": ["formats", "codes", "sound", "images"]},
 "art": {"images": "Every pixel here measured one colour. The other two are a good guess."}}
```
2. `sound`'s closing paragraph (`sound.md`, section 8, "Closing paragraph") becomes: "Sound became numbers and came back. Next: [Digital Images: From Light to Numbers](#images) does the same for light." `images` closes on `machine`.
3. `formats#numbers`, after "…delivering this grid in the end.": "[Digital Images](#images) shows where the numbers come from and which colour they mean."
4. `ch_found_formats.py`, explanation of `fmt-ex-png-chunks`: "colour profiles" becomes `[colour profiles](#images/profiles)`.
5. `formats#metadata`, box "Before you share a file", first sentence becomes: "Look first: `exiftool photo.jpg` (from Homebrew) lists every tag, and `exiftool -all= photo.jpg` removes them, the [colour profile](#images/profiles) included." It is a `tip`; the locked kinds are `danger`, `warn` and `gotcha` (`LOCKED` in `tools/restructure.py`).
6. `hack-osint#leaks`, the paragraph before widget `hkexif`, after "…only reads those files.": "It removes the [colour profile](#images/profiles) too."
7. `hdmi#chroma`, after "…maps a stored value to brightness.": "Still pictures use [transfer functions](#images/transfer) too."
8. `css#colours` (`data/base/css.json`), after "…in scripts and checks.": "What a wider gamut means: [Digital Images](#images/gamut)."
9. `xml#svg`, after "…stay sharp at any zoom.": "[Raster and vector](#images/raster-vector) compares this with a grid of pixels."
10. `opencv#light-and-colour`, after "…before a file appears on disk.": "[Digital Images](#images/raw) walks through those steps."
11. Usual records: `dist/`, generated tables, counts, the Welcome map.

The opening of `machine` is `sound`'s change (`sound.md`, section 8, item 3); `images` adds nothing there. No locked box changes. No chapter loses text.

## 9. Open questions for Gotti

1. Is the synthetic raw file enough, or also a real camera file (MBs, licence to check)? Recommendation: synthetic only.
2. Approve the link and box sentences (section 8, items 3 to 10) and the neighbour fix (item 2)?
3. `sips` and Preview may refuse the made-up camera's DNG. Will you run project step 6 once on your Mac before release?

## 10. Sources

All read 28 December 2026.

1. EMVA 1288 Release 4.0 Linear: https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf
2. Bayer patent: https://patentimages.storage.googleapis.com/89/c6/87/c4fb7fbb6d0a0d/US3971065.pdf
3. Palum (Kodak): https://www.imaging.org/common/uploaded%20files/pdfs/Papers/2001/PICS-0-251/4631.pdf
4. CSS Color 4: https://www.w3.org/TR/css-color-4/
5. ITU-R BT.709-6: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf
6. ITU-R BT.2020-2: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf
7. ICC.1:2022: https://archive.color.org/specification/ICC.1-2022-05.pdf
8. PNG, 3rd ed.: https://www.w3.org/TR/png-3/
9. Library of Congress, DNG format description: https://www.loc.gov/preservation/digital/formats/fdd/fdd000188.shtml
10. Apple, About Apple ProRAW: https://support.apple.com/en-us/119916
11. Apple WWDC21, session 10160: https://developer.apple.com/videos/play/wwdc2021/10160/
12. Apple, iPhone HDR camera settings: https://support.apple.com/guide/iphone/adjust-hdr-camera-settings-iph2cafe2ebc/ios
13. Debevec and Malik, 1997: https://www.pauldebevec.com/Research/HDR/debevec-siggraph97.pdf
14. Reinhard et al., UUCS-02-001: https://www-old.cs.utah.edu/docs/techreports/2002/pdf/UUCS-02-001.pdf
15. Android, Ultra HDR image format: https://developer.android.com/media/platform/hdr-image-format
16. W3C SVG 2, Introduction: https://www.w3.org/TR/SVG2/intro.html
17. Wyman, Sloan, Shirley, JCGT 2013: https://jcgt.org/published/0002/02/01/paper.pdf
18. W3C Media Queries 5 (`color-gamut`): https://www.w3.org/TR/mediaqueries-5/
19. `sips` man page (third-party copy): https://keith.github.io/xcode-man-pages/sips.1.html (check with `man sips`)
20. ColorSync Utility guide: https://support.apple.com/guide/colorsync-utility/view-and-compare-color-profiles-csync004/mac
21. Preview guide: https://support.apple.com/guide/preview/apply-a-color-profile-to-an-image-prvw41540291/mac
22. Apple, `CGColorSpace.displayP3`: https://developer.apple.com/documentation/coregraphics/cgcolorspace/displayp3
23. Apple, `kMDItemColorSpace`: https://developer.apple.com/documentation/coreservices/kmditemcolorspace
24. OpenCV docs source: https://raw.githubusercontent.com/opencv/opencv/4.x/modules/imgproc/doc/colors.markdown
25. Apple TN2313: https://developer.apple.com/library/archive/technotes/tn2313/_index.html
26. Apple, camera RAW formats supported: https://support.apple.com/en-us/106350
27. ExifTool, EXIF tag names: https://exiftool.org/TagNames/EXIF.html
28. ExifTool FAQ, question 32: https://exiftool.org/faq.html
29. ExifTool manual: https://exiftool.org/exiftool_pod.html
30. Apple, `kMDItemProfileName`: https://developer.apple.com/documentation/coreservices/kmditemprofilename

Not read: IEC 61966-2-1 (sold), CIE publications. Refused: `patents.google.com`, `docs.opencv.org`, `www.iso.org`, `www.freepatentsonline.com`, and `helpx.adobe.com` (403 to the reviewer): the DNG specification is not cited.
