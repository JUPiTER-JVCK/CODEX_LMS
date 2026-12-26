# Rebuild uart.csv and i2c.csv from the text exports of the samples.
# The captures are synthetic, not recorded from a board.

from pathlib import Path


def expand_uart(src, dst):
    rows = ['rx']
    for line in Path(src).read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        level, count = line.split()
        rows.extend([level] * int(count))
    Path(dst).write_text('\n'.join(rows) + '\n', encoding='utf-8')


def expand_i2c(src, dst):
    rows = ['sda,scl']
    for line in Path(src).read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        sda, scl, count = line.split()
        rows.extend([f'{sda},{scl}'] * int(count))
    Path(dst).write_text('\n'.join(rows) + '\n', encoding='utf-8')


if __name__ == '__main__':
    expand_uart('uart-samples.txt', 'uart.csv')
    expand_i2c('i2c-samples.txt', 'i2c.csv')
    print('wrote uart.csv and i2c.csv')
