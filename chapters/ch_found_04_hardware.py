from lib import *

# Placeholder. Gotti writes this chapter. Do not fill it, merge it or remove it.
blocks = [
    P('This chapter is being written.'),
    H2('Key terms and what comes next', 'next'),
    P('Next: [Embedded Hardware: What the Pins Say](#hw-embedded), which reads the voltages and the buses on those pins.'),
]

CHAPTER = chapter('hardware', 'Hardware', 'The physical parts of a computer.', 'machine', 0, [], blocks, [],
                  level='core', part='found', file='020a-hardware.gm')
