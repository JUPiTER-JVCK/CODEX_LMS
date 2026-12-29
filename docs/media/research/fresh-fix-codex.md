# Fresh-reader fixes for sound, images, screens and circuits

Base `origin/media/wave-c` at `2fa96c1`. The entries below follow the order of the 42 original findings. [Fresh-read report](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/b68e880/docs/media/research/fresh-read-codex.md)

## Sound

| # | Section and finding | Decision | Change |
| --- | --- | --- | --- |
| 1 | `waves` · “a changing voltage” | Fixed | Defined voltage as a difference between two points and connected its changes to the microphone’s pressure reading. |
| 2 | `level` · “the largest number” | Fixed | Defined full scale as the reference magnitude and explained smaller swings and silence. |
| 3 | `level`, `bits` · RMS and the factor of 10 | Fixed | Explained how RMS is calculated and put the power-ratio rule beside the quantisation example, with a reminder in the exercise hint. |
| 4 | `sampling` · `16384 * math.sin(...)` | Fixed | Explained elapsed time, radians and the chosen peak before the example. |
| 5 | `aliasing` · “14 dB quieter” | Fixed | Gave the remaining alias amplitude as about a fifth and kept the local wagon-wheel example. |
| 6 | `pcm` · the repeated WAV header explanation | Fixed | Used the space for channel interleaving and one sample per channel per frame. Kept the link to File Formats. |
| 7 | `path` · DMA and block timing | Fixed | Spelled out direct memory access and put the frames-per-second division before the latency sum. |
| 8 | `pc-audio` · 1,000 bits out and 500 in | Fixed | Connected the 500 clock cycles in a frame to the two bits per cycle outwards and one inwards. |
| 9 | `smaller` · “Rice coding, a cousin of Huffman’s” | Fixed | Kept the short-code analogy and the Huffman link. The example centres on prediction and masking. |
| 10 | `practice` · “peak TODO” versus a tone’s dBFS | Fixed | Explained that the starter estimates individual tone levels while peak measures the largest sample magnitude. |

## Digital Images

| # | Section and finding | Decision | Change |
| --- | --- | --- | --- |
| 11 | `sensor` · gain and “exposure 1” | Fixed | Defined gain and connected the longer teaching exposure to shutter time and collected light. |
| 12 | `colour-filter` · “bilinear” | Fixed | Explained interpolation along rows and columns before the local averaging example. |
| 13 | `transfer` · the sRGB name and value 128 | Fixed | Introduced sRGB as a shared meaning for stored RGB and showed `c = 128 / 255` before reading the curve. |
| 14 | `transfer` · OpenCV weights and PQ/HLG | Fixed | Stated the difference between weighting linear light and weighting stored values locally. Kept the onward examples as links. |
| 15 | `gamut` · “divide the brightness out” | Fixed | Explained why common scaling leaves chromaticity unchanged and how a brightness match can still exceed a channel’s range. |
| 16 | `profiles` · PNG chunk precedence | Fixed | Explained what each option supplies while keeping the precedence. |
| 17 | `raw` · divide by neutral instead of multiplying | Fixed | Connected the reciprocal of each neutral value to the earlier gains and noted how this file normalises green. |
| 18 | `raw` · “a grey does not need it” | Fixed | Limited the observation to matching rounded bytes for the grey patch in this teaching file. |
| 19 | `hdr-photo` · “the mean of the logarithms” | Fixed | Added the return to light units and named the geometric mean. |
| 20 | `raster-vector` · `viewBox` | Fixed | Defined it as the coordinate rectangle fitted into the output. |
| 21 | `practice` · `to_srgb` matrix direction | Fixed | Explained the two forward steps, the effect of row scaling, and what the inverse then maps. |
| 22 | `glossary-and-next-steps` · repeated transition to Video | Fixed | Kept the linked transition that introduces the clock. |

## Screens and Touch

| # | Section and finding | Decision | Change |
| --- | --- | --- | --- |
| 23 | `pixels` · “67 pixels per degree” | Fixed | Located the one-degree span at the centre of the view and explained how it covers more pixels as distance increases. |
| 24 | `pixels`, `practice` · points, scale and native resolution | Fixed | Introduced the rendered buffer before the project uses it to explain scaled displays. |
| 25 | `tv-names` · repeated interlacing explanation | Fixed | Kept the definitions of the p and i suffixes and left the moving-edge example in Video. |
| 26 | `pixels`, `tv-names` · repeated scaling explanation | Fixed | Kept a short introduction at native resolution and put the detail about softness with the worked scaling cases. |
| 27 | `lcd` · light that “swings” and TN, VA, IPS | Fixed | Described the polariser using wave vibration and gave a short meaning for each crystal arrangement. |
| 28 | `pixel-matrix` · what holds the value | Fixed | Identified the transistor as the switch and the capacitor as the part that holds the setting. |
| 29 | `refresh` · what the smear calculation includes | Fixed | Stated that the hold-time model starts with sharp frames and assumes instant pixel response. |
| 30 | `capacitive`, `touch-grid` · the glass constant and the two touch readings | Fixed | Explained the comparison with vacuum and contrasted the row-to-column measurement with capacitance to ground. |
| 31 | `touch-events`, `practice` · the sync mark and `SYN` | Fixed | Connected each illustrated row to a sync mark and to emitting the snapshot the Python exercise asks for. |
| 32 | `screen-types`, `lcd`, `led-walls` · repeated shop-label warning | Skipped | The table classifies light sources and LCD explains the backlight. The teaching text already places the shop-label warning in LED walls, with later retrieval practice. |

## Circuits

| # | Section and finding | Decision | Change |
| --- | --- | --- | --- |
| 33 | `loop` · antenna impedance and the USB budget | Fixed | Put both forward examples after the local power calculation. |
| 34 | `series-parallel`, `divider` · “the 2.5 V becomes 1.67 V” | Fixed | Identified the two parallel paths, gave the 5 kΩ equivalent and substituted it into the divider formula. |
| 35 | `capacitor` · “the last one” and `0.8473 × R × C` | Fixed | Named the line capacitance and tied the rise time to the two points on the charging curve. |
| 36 | `coil` · “its size L” and `τ = L / R` | Fixed | Named inductance and the series resistance in the current’s time constant. |
| 37 | `active`, `amplifier` · how feedback holds the operating point | Fixed | Explained the inverter’s feedback direction, the amplifier inputs and the return path to the − input. |
| 38 | `oscillator`, `clock` · what “in step” means for a PLL | Fixed | Described phase error as the timing difference between divided and reference edges. |
| 39 | `clock` · ppm and multiplication | Fixed | Used an extra tick per million and explained why multiplying both counts keeps the fractional error. |
| 40 | `relay` · what a Zener diode does | Fixed | Defined its reverse conduction at its rated voltage before using it in the explanation. |
| 41 | `motion` · speaker peak versus average power | Fixed | Stated the sine-wave assumption, gave the RMS conversion and distinguished average power from peak current. |
| 42 | `practice` · repeated relay case | Fixed | Linked back to the 5 V example and made the 3 V relay the case to work through. |

## Study time

The table uses the repository’s study-time formula. The rounded times shown to readers stay the same.

| Chapter | Before, minutes | After, minutes | Change, minutes | Stated minutes |
| --- | ---: | ---: | ---: | ---: |
| Sound | 119.808 | 120.168 | +0.360 | 120 |
| Digital Images | 132.922 | 133.212 | +0.290 | 135 |
| Screens and Touch | 120.177 | 120.202 | +0.025 | 120 |
| Circuits | 116.783 | 117.298 | +0.515 | 115 |

Generated chapter data was compared with the base for IDs and callout contents. Every ID and callout matched. Runnable examples and recorded output also matched.

## Verification

- Built the book with `tools/chapters.py` and `tools/build.py`. The repository-wide `tools/study_times.py --check` passed.
- `test/sound.py` passed on its own. An earlier run alongside the other browser suites reported 11 failures in the real-time checks for playback duration, fades and Stop.
- `test/images.py`, `test/screens.py` and `test/circuits.py` passed. Native ngspice was **NOT RUN** because it was unavailable. The circuits suite compared the Python bench with the recorded ngspice values.
- `test/links.py` passed, including checks for 6,085 old addresses and 374 redirects in the browser.
