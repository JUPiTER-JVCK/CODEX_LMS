from rf import *

# Part "RF & Wireless Instruments", chapter 9 of 10: BLE and IEEE 802.15.4 from chips to application, with bytes from ble-pairing, zigbee-join and thread-mle.
# Lab: rflayers (src/ws-9-rf-b.js). The channel-selection and spreading code was checked against published sample values; see test/rf.py.

blocks = [
    P('''You press “unlock” on a phone. The word is six letters long. What crosses the air is more than four times as many bytes, on a channel that nobody chose by hand, inside a packet that was numbered, checked, encrypted and acknowledged. Each of these jobs belongs to a **layer**, and each layer is a place where something can be measured, can fail, or can be attacked.
    [Bluetooth and BLE](#ble) and [Zigbee, Thread and Matter](#lowpower) explained these systems from the point of view of security. This chapter goes through the same captures from the bottom up, as a [sniffer](#rfdev-nrf) sees them, and slowly enough to reach the bits. At the end you can look at a line in Wireshark and say which layer produced it.'''),
    no_hardware('All packets come from the three lab captures `ble-pairing`, `zigbee-join` and `thread-mle`.'),

    H2('Two stacks side by side', 'stacks'),
    ASCII('''
                       ⟪b:Bluetooth LE⟫                 ⟪g:Zigbee⟫                 ⟪m:Thread, Matter⟫
                  ┌───────────────────────┬───────────────────────┬───────────────────────┐
      ⟪d:meaning⟫     │ profile: lock, battery│ ZCL: on/off, lighting │ Matter clusters       │
                  ├───────────────────────┼───────────────────────┼───────────────────────┤
      ⟪d:access⟫      │ GATT and ATT          │ APS: endpoints, groups│ CoAP or Matter, UDP   │
                  ├───────────────────────┼───────────────────────┼───────────────────────┤
      ⟪d:network⟫     │ (none: one hop)       │ NWK: mesh routing     │ IPv6, 6LoWPAN, mesh   │
                  ├───────────────────────┼───────────────────────┴───────────────────────┤
      ⟪d:link⟫        │ L2CAP + link layer    │ ⟪y:IEEE 802.15.4 MAC⟫                             │
                  ├───────────────────────┼───────────────────────────────────────────────┤
      ⟪d:radio⟫       │ GFSK, 40 channels     │ ⟪y:IEEE 802.15.4 PHY⟫: O-QPSK, 16 channels        │
                  └───────────────────────┴───────────────────────────────────────────────┘
    '''),

    H2('Glossary and next steps'),
    P('''You can now follow a message from chips and hops up to a command, and you can say on which layer your evidence stands. These radios are made for the distances inside a house. Next: [LoRa and LoRaWAN](#lora) sends a few bytes over kilometres and pays for the distance with time. Later, the [capstone](#rf-capstone) puts the instruments together, with a rule that is harder than any decoder: leave out what you cannot support.'''),
]

CHAPTER = chapter('rfdev-layers', 'BLE and 802.15.4, Layer by Layer',
                  'Read Bluetooth LE, Zigbee and Thread packets from the radio up: chips, CRCs, hopping, acknowledgements, addresses, attributes and compressed IPv6',
                  'rfdev-nrf', 130,
                  ['Place any BLE, Zigbee or Thread field on its layer', 'Calculate airtime for four BLE PHYs and for 802.15.4', 'Check a Bluetooth CRC, and compute both hopping rules', 'Decode advertising data, ATT messages, MAC headers and ZCL reports', 'Explain how 6LoWPAN fits IPv6 into 127 bytes', 'Find faults and threats one layer at a time'],
                  blocks, [('PDU', 'protocol data unit: the message of one layer, header and contents'), ('access address', 'the 32-bit number at the start of a BLE packet that tells connections apart'), ('LE Coded PHY', 'a slower Bluetooth LE mode with error correction and longer range'), ('SN and NESN', 'one-bit packet number and expected number in a BLE connection'),
                           ('channel map', 'the list of channels that a BLE connection may use'), ('supervision timeout', 'how long a BLE link may be silent before it counts as lost'), ('handle', 'the number of a row in a device’s attribute table'), ('chip', 'one element of a spreading pattern; 802.15.4 sends 32 for every 4 bits'),
                           ('CSMA/CA', 'listen first, wait a random time, then send'), ('APS', 'the Zigbee layer that addresses endpoints and clusters'), ('ZCL', 'Zigbee Cluster Library: the common commands and attributes'), ('6LoWPAN', 'the layer that compresses and fragments IPv6 for 802.15.4'), ('dispatch', 'the first byte of a 6LoWPAN frame, which says what follows'), ('border router', 'the device that connects a Thread mesh to other IP networks')],
                  part='rf', file='92e5-rfdev-layers.gm')
