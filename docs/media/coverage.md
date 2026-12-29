# Coverage map: your list against the book

Checked against `main` at `3179942` (27 December 2026, 202 chapters), by searching every chapter's source and reading the borderline ones.

**69 rows:** 17 🟢 already taught (skip) · 22 🟡 partly there (extend) · 30 🔴 missing (new material)

- 🟢 **skip**: the book explains it. Link to it, do not write it again.
- 🟡 **extend**: a sentence, a neighbouring idea or half the topic is there. Add only what is missing.
- 🔴 **new**: not taught.

A 🟢 row with a chapter under **Goes to** needs only the one-line edit named under **Add**.

The Wikipedia links are the ones from your list. The researcher uses them to find its way, then cites primary sources.

## Hardware

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [Random-access memory](https://en.wikipedia.org/wiki/Random-access_memory) | 🟡 extend | `hardware` | computers#hardware and machine#memory teach memory as a model | Physical modules, channels, ECC |
| [Hard disk drives](https://en.wikipedia.org/wiki/Hard_disk_drive) | 🔴 new | `hardware` | No chapter mentions hard disks | Platters, heads, seek time, compare with SSD |
| [Solid-state drives](https://en.wikipedia.org/wiki/Solid-state_drive) | 🟡 extend | `hardware` | machine#ssd teaches wear and the model | SATA and NVMe only; link the model |
| [Processor](https://en.wikipedia.org/wiki/Central_processing_unit) | 🟡 extend | `hardware` | machine#cycle, os-internals#scheduling | Package, socket, cores on a real part |
| [Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit) | 🟡 extend | `hardware` | machine#gpu | Integrated against discrete card |
| [NICs](https://en.wikipedia.org/wiki/Network_interface_controller) | 🟡 extend | `hardware` | Two passing mentions | The part, MAC address, offload; link net-local |
| Bluetooth device hardware | 🟡 extend | `ble` | ble covers the radio; rfdev-nrf one chip | Controller, host and HCI |
| [Wireless adapters](https://en.wikipedia.org/wiki/Wireless_network_interface_controller) | 🟢 skip | — | rfdev-alfa, rfdev-stack | — |
| [USB](https://en.wikipedia.org/wiki/USB) | 🟡 extend | `hardware` | rfdev-alfa#usb and #port, hack-physical#usb | Connectors, versions, classes, USB-C, Power Delivery |
| [Display device](https://en.wikipedia.org/wiki/Display_device) | 🟡 extend | `screens` | hdmi#panels covers televisions | One overview of screen types |
| [Circuits](https://en.wikipedia.org/wiki/Electrical_network) | 🟡 extend | `circuits` | hw-embedded#voltage, machine#switch | Networks of parts; link voltage and gates |

## Primary topics

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [Audio (sound, audio signal)](https://en.wikipedia.org/wiki/Sound) | 🔴 new | `sound` | Sound files and effects appear; no chapter teaches sound. Your list names audio twice | Waves, sampling, bit depth, ADC and DAC |
| [Video](https://en.wikipedia.org/wiki/Video) | 🔴 new | `video` | formats#everyday opens one MP4 | Frames, size arithmetic, compression |
| [Digital imaging](https://en.wikipedia.org/wiki/Digital_imaging) | 🟡 extend | `images` | formats#numbers and opencv#pixels treat pictures as numbers | Sensor, colour filter, processing |

## Screens and touch

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [OLED display](https://en.wikipedia.org/wiki/OLED_display) | 🟡 extend | `screens` | hdmi#panels, lab-hdmi-panel | Pixel structure and ageing; do not repeat the lab |
| [LCD](https://en.wikipedia.org/wiki/LCD) | 🟡 extend | `screens` | hdmi#panels, lab-hdmi-panel | Liquid crystal and colour filter in more depth |
| [LED displays](https://en.wikipedia.org/wiki/LED_displays) | 🟡 extend | `screens` | hdmi#panels (LED backlight, MiniLED) | True LED walls and MicroLED |
| [AMOLED](https://en.wikipedia.org/wiki/AMOLED) | 🔴 new | `screens` | No mention | Active matrix against passive |
| [Super AMOLED](https://en.wikipedia.org/wiki/AMOLED#Super_AMOLED) | 🔴 new | `screens` | No mention | One row: a maker's name for a touch-layer design |
| [High-definition television](https://en.wikipedia.org/wiki/High-definition_television) | 🔴 new | `screens` | One mention | 720p, 1080i, 1080p, then UHD |
| [Capacitive sensing](https://en.wikipedia.org/wiki/Capacitive_sensing) | 🔴 new | `screens` | No mention | How a finger changes capacitance |
| [Touchscreens](https://en.wikipedia.org/wiki/Touchscreen) | 🔴 new | `screens` | Passing mentions only | Resistive, capacitive, touch controller |
| [Display resolution](https://en.wikipedia.org/wiki/Display_resolution) | 🟡 extend | `screens` | hdmi uses 4K figures | Pixels, density, scaling |
| [Aspect ratio](https://en.wikipedia.org/wiki/Display_aspect_ratio) | 🔴 new | `screens` | Only an HTML sizing use | 4:3, 16:9, 21:9 arithmetic |
| [Refresh rate](https://en.wikipedia.org/wiki/Refresh_rate) | 🟡 extend | `screens` | hdmi#timing | What the panel does between frames; link timing |

## HDR and colour

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [HDR imaging (photography)](https://en.wikipedia.org/wiki/HDR_imaging) | 🔴 new | `images` | Only HDR video in hdmi#chroma | Bracketing and tone mapping |
| [HDR10](https://en.wikipedia.org/wiki/HDR10) | 🟢 skip | — | hdmi#chroma | — |
| [HDR10+](https://en.wikipedia.org/wiki/HDR10+) | 🟢 skip | — | hdmi#chroma | — |
| [Dolby Vision](https://en.wikipedia.org/wiki/Dolby_Vision) | 🟢 skip | — | hdmi#chroma | — |
| [HLG](https://en.wikipedia.org/wiki/Hybrid_log%E2%80%93gamma) | 🟢 skip | — | hdmi#chroma, hdmi#edid | — |
| [Rec. 2100](https://en.wikipedia.org/wiki/Rec._2100) | 🟢 skip | — | hdmi#chroma (as BT.2100) | — |
| [Color reproduction](https://en.wikipedia.org/wiki/Color_reproduction) | 🔴 new | `images` | No chapter teaches gamut or colour spaces | Gamut, white point, colour profiles |

## Display links

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [HDMI](https://en.wikipedia.org/wiki/HDMI) | 🟢 skip | — | hdmi | — |
| [Display Data Channel](https://en.wikipedia.org/wiki/Display_Data_Channel) | 🟢 skip | — | hdmi#edid | — |
| [Enhanced EDID (E-EDID)](https://en.wikipedia.org/wiki/Extended_display_identification_data#Enhanced_EDID_%28E-EDID%29) | 🟢 skip | `hdmi` | hdmi#edid teaches the base block and CTA-861 extension | Add the name E-EDID in passing |
| [Consumer Electronics Control](https://en.wikipedia.org/wiki/Consumer_Electronics_Control) | 🟢 skip | — | hdmi#control | — |
| [HDCP](https://en.wikipedia.org/wiki/High-bandwidth_Digital_Content_Protection) | 🟢 skip | — | hdmi#control | — |
| [DisplayPort](https://en.wikipedia.org/wiki/DisplayPort) | 🟡 extend | `hdmi` | One sentence today; a full section approved | A section: lanes, AUX channel, adapters |
| [DisplayID](https://en.wikipedia.org/wiki/DisplayID) | 🔴 new | `hdmi` | No mention | Short subsection after EDID |
| [HDMI Ethernet Channel](https://en.wikipedia.org/wiki/HDMI_Ethernet_Channel) | 🔴 new | `hdmi` | Cable names with Ethernet only | Short paragraph; check its current status |
| [AV.link](https://en.wikipedia.org/wiki/AV.link) | 🔴 new | `hdmi` | No mention | Where CEC came from |
| [Plug and play](https://en.wikipedia.org/wiki/Plug_and_play) | 🔴 new | `hardware` | No mention | Detect, identify, load a driver; link rfdev-stack and hdmi |
| [Serial communications](https://en.wikipedia.org/wiki/Serial_communications) | 🟢 skip | — | hw-embedded#uart | — |
| [Analog video](https://en.wikipedia.org/wiki/Analog_video) | 🔴 new | `video` | No mention | Composite, component, VGA as history |

## Video, coding and streaming

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [Frame rate](https://en.wikipedia.org/wiki/Frame_rate) | 🔴 new | `video` | One CSS mention | 24, 30, 60 and motion |
| [Transmission bit rate](https://en.wikipedia.org/wiki/Bit_rate#Gross_bit_rate) | 🟡 extend | `video` | hdmi#timing and rfdev-alfa#phy compute rates | Gross against net bit rate |
| [Audio and video synchronization](https://en.wikipedia.org/wiki/Audio-to-video_synchronization) | 🔴 new | `video` | No mention | Timestamps, lip sync |
| [Video coding formats](https://en.wikipedia.org/wiki/Video_coding_format) | 🔴 new | `video` | No mention | H.264, HEVC, AV1; container against codec |
| [Encoder](https://en.wikipedia.org/wiki/Encoder_%28digital%29) | 🟡 extend | `video` | formats#jpeg and ai-images use encoders | Encoder and decoder roles |
| [Video codec](https://en.wikipedia.org/wiki/Video_codec) | 🔴 new | `video` | Not taught | Key frames, motion, quality against size |
| [Uncompressed video](https://en.wikipedia.org/wiki/Uncompressed_video) | 🔴 new | `video` | No mention | Work out the data rate by hand |
| [Raw image format](https://en.wikipedia.org/wiki/Raw_image_format) | 🔴 new | `images` | No mention | DNG, sensor data before processing |
| [Raster graphics](https://en.wikipedia.org/wiki/Raster_graphics) | 🟡 extend | `images` | formats#numbers builds a tiny raster file | Raster against vector |
| [Streaming media (audio and video streams, network streaming)](https://en.wikipedia.org/wiki/Streaming_media) | 🔴 new | `streaming` | WebRTC named once in webproto. Your list names this twice | Buffering, HLS, DASH, RTP, WebRTC |
| [Live television / transmission](https://en.wikipedia.org/wiki/Live_television) | 🔴 new | `streaming` | No mention | Broadcast against live streaming, latency |

## Audio hardware

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [AC'97](https://en.wikipedia.org/wiki/AC'97) | 🔴 new | `sound` | No mention | Controller and codec split |
| [Intel HD Audio](https://en.wikipedia.org/wiki/Intel_HD_Audio) | 🔴 new | `sound` | No mention | What replaced AC'97 |

## Bluetooth and radio

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [List of Bluetooth protocols](https://en.wikipedia.org/wiki/List_of_Bluetooth_protocols) | 🟡 extend | `ble` | ble teaches the Low Energy stack; Classic only compared | Classic stack: L2CAP, SDP, RFCOMM, AVDTP, A2DP |
| [SBC (codec)](https://en.wikipedia.org/wiki/SBC_%28codec%29) | 🔴 new | `ble` | No mention | The codec every A2DP device has |
| [Video Distribution Profile](https://en.wikipedia.org/wiki/List_of_Bluetooth_profiles#Video_Distribution_Profile_%28VDP%29) | 🔴 new | `ble` | No mention | One or two sentences |
| [Round-robin scheduling](https://en.wikipedia.org/wiki/Round-robin_scheduling) | 🟢 skip | `ble` | os-internals#scheduling | Link it if Bluetooth polling is explained |
| [Path loss (air and obstacles)](https://en.wikipedia.org/wiki/Path_loss) | 🟢 skip | — | rf-physics#budget, #multipath | — |
| [Physical layer](https://en.wikipedia.org/wiki/Physical_layer) | 🟢 skip | — | networks, ble#ble-phy, rf-physics#layers | — |
| [Radio receiver](https://en.wikipedia.org/wiki/Receiver_%28radio%29) | 🟢 skip | — | sdr-basics#inside and #chain | — |

## Electronics and data

| Item | State | Goes to | In the book today | Add |
|---|---|---|---|---|
| [Passive and active components](https://en.wikipedia.org/wiki/Passivity_%28engineering%29) | 🔴 new | `circuits` | No mention | Resistor, capacitor, coil against transistor |
| [Electromechanics](https://en.wikipedia.org/wiki/Electromechanics) | 🔴 new | `circuits` | No mention | Relay, motor, speaker, disk arm |
| [Amplifier](https://en.wikipedia.org/wiki/Amplifier) | 🟡 extend | `circuits` | sdr-basics#chain shows an LNA | Gain, noise, clipping |
| [Oscillator](https://en.wikipedia.org/wiki/Electronic_oscillator) | 🟡 extend | `circuits` | Named in sdr-basics | Crystal, clock, PLL |
| [Information processing](https://en.wikipedia.org/wiki/Data_processing) | 🟢 skip | — | datascience, data-stream; too broad for its own section | — |

## Work by destination

| Destination | New or existing | Rows |
|---|---|---|
| `sound` | new, Data Representation and Algorithms | 3: Audio (sound, audio signal), AC'97, Intel HD Audio |
| `images` | new, Data Representation and Algorithms | 5: Digital imaging, HDR imaging (photography), Color reproduction, Raw image format, Raster graphics |
| `video` | new, Data Representation and Algorithms | 9: Video, Analog video, Frame rate, Transmission bit rate, Audio and video synchronization, Video coding formats, Encoder, Video codec, Uncompressed video |
| `screens` | new, Hardware and Operating Systems | 12: Display device, OLED display, LCD, LED displays, AMOLED, Super AMOLED, High-definition television, Capacitive sensing, Touchscreens, Display resolution, Aspect ratio, Refresh rate |
| `circuits` | new, Hardware and Operating Systems | 5: Circuits, Passive and active components, Electromechanics, Amplifier, Oscillator |
| `streaming` | new, Networking | 2: Streaming media (audio and video streams, network streaming), Live television / transmission |
| `hdmi` | existing, new subsections | 5: Enhanced EDID (E-EDID), DisplayPort, DisplayID, HDMI Ethernet Channel, AV.link |
| `ble` | existing, new section | 5: Bluetooth device hardware, List of Bluetooth protocols, SBC (codec), Video Distribution Profile, Round-robin scheduling |
| `hardware` | your placeholder, approved for agents to write | 8: Random-access memory, Hard disk drives, Solid-state drives, Processor, Graphics processing unit, NICs, USB, Plug and play |
