import time
import os

from machine import Pin
from screen import screen
from rotary_irq_rp2 import RotaryIRQ
import json
import si5351

STEPS = [100, 1000, 10000, 100000, 1000000, 10000000]
MIN_FREQ = 8_000
MAX_FREQ = 150_000_000


def save_cfg(scr):
    with open('config.json', 'wt') as fd:
        json.dump({'freq': scr.freq, 'step': scr.step, 'out': scr.out_status}, fd)


def load_cfg(scr, r):
    if 'config.json' in os.listdir('/'):
        with open('config.json', 'rt') as fd:
            cfg = json.load(fd)
            if 'step' in cfg and cfg['step'] in STEPS:
                scr.step = cfg['step']

            if 'freq' in cfg:
                scr.freq = cfg['freq']
                r.set(value=scr.freq[0], incr=scr.step, max_val=MAX_FREQ)
            
            if 'out' in cfg:
                scr.out_status = cfg['out']
    else:
        save_cfg(scr)


def main():
    # 16 push, 15 back, 17 tra, 14 trb
    r = RotaryIRQ(pin_num_clk=14,
                  pin_num_dt=17,
                  min_val=MIN_FREQ,
                  max_val=MAX_FREQ,
                  reverse=False,
                  pull_up=True,
                  range_mode=RotaryIRQ.RANGE_WRAP)
    
    scr = screen()
    clkgen = si5351.SI5351(scr.i2c)
    clkgen.init(si5351.CRYSTAL_LOAD_0PF, 25000000, -4000)
    load_cfg(scr, r)

    lock_irq = 0

    for idx in range(3):
        clkgen.set_freq(idx, scr.freq[idx] * 100)
        clkgen.output_enable(idx, scr.out_status[idx])
        clkgen.drive_strength(idx, si5351.DRIVE_2MA)


    def on_btn(s):
        nonlocal scr, r, lock_irq
        if time.ticks_ms() > lock_irq:
            scr.selection += 1
            if scr.selection > 6:
                scr.selection = 0

            if scr.selection >= 0 and scr.selection < 3:
                r.set(value=scr.freq[scr.selection], incr=scr.step, min_val=MIN_FREQ, max_val=MAX_FREQ)
            elif scr.selection == 3:
                r.set(value=STEPS.index(scr.step), incr=1, min_val=0, max_val=len(STEPS))
            elif scr.selection < 7:
                r.set(value=1 if scr.out_status[scr.selection - 4] else 0, incr=1, min_val=0, max_val=1)

            print('Selection: ', scr.selection)
            lock_irq = time.ticks_ms() + 500

    btn = Pin(16, Pin.IN, Pin.PULL_UP)
    btn.irq(on_btn, Pin.IRQ_FALLING)

    val_old = r.value()
    scr.update()
    upd_tmr = time.ticks_ms()
    while True:
        val_new = r.value()

        if val_old != val_new:
            val_old = val_new
            print('Rotary value: ', val_new)
            if scr.selection >= 0 and scr.selection < 3:
                scr.freq[scr.selection] = val_old
                clkgen.set_freq(scr.selection, scr.freq[scr.selection] * 100)
            elif scr.selection == 3:
                scr.step = STEPS[val_old % len(STEPS)]
            elif scr.selection < 7:
                scr.out_status[scr.selection - 4] = True if val_old else False
                clkgen.output_enable(scr.selection - 4, scr.out_status[scr.selection - 4])
            else:
                scr.selection = 0
            scr.update()
            save_cfg(scr)

        if time.ticks_ms() > upd_tmr:
            scr.update()
            upd_tmr = time.ticks_ms() + 250


if __name__ == '__main__':
    main()
