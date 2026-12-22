# RF lab files

These files belong to the part **RF & Wireless Instruments** (`#rf-physics` to `#rf-capstone`). Everything here is **synthetic**: the addresses, callsigns, names and readings are invented, and nothing was recorded from the air or from a real machine.

| File | Used in | Contents |
| --- | --- | --- |
| `adapter_reports.json` | `#rfdev-alfa` | What four Linux kernels might report about one Wi-Fi adapter |
| `rtl433_lab.jsonl` | `#sdr-decode` | Sensor messages with repeats, a foreign sensor and an implausible value |
| `rtl_power_433.csv` | `#sdr-decode` | Five sweeps around 433.92 MHz with a moving peak |
| `adsb_frames.json` | `#sdr-decode` | Three valid Mode S frames and one with a flipped bit |
| `adsb_position.json` | `#sdr-decode` | An even and an odd position frame of an invented aircraft |
| `sensor_pulses.json` | `#sdr-signals` | Pulse and gap lengths of an unknown on-off sensor, three recordings |
| `nrf_boards.json` | `#rfdev-nrf` | Button and light pins of two nRF52840 dongles |
| `assets.json` | `#rf-capstone` | The authorised asset list |
| `manifest.json` | tests | SHA-256 of each file |

The Wi-Fi beacon capture is `labs/wireless/wifi-beacons.pcap`.

## Rebuild or check

The generator uses only the Python standard library and always writes the same bytes. Run it from the repository root:

```sh
python3 tools/rf_fixtures.py
python3 tools/rf_fixtures.py --check
python3 tools/rf_fixtures.py --iq tone_1024k.cu8
```

The last command writes a 128 KiB I/Q recording of a 100 kHz tone at 1.024 MS/s. It is not kept in the repository.

## With your own hardware

Capture only your own devices and networks, equipment you have written permission to test, or broadcasts meant for the public. Do not commit real captures: they can contain other people's addresses.
