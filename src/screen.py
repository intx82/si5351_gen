import machine
import time
from sh1106 import SH1106_I2C

class screen:
    def __init__(self) -> None:
        self.i2c = machine.I2C(0, sda=machine.Pin(4), scl=machine.Pin(5), freq=1_000_000)
        self.disp = SH1106_I2C(132,64, self.i2c)
        #self.freq_fnt = TitilliumWeb_Regular11(self.disp)
        self.freq = [0,0,0]
        self.out_status = [False, False, False]
        self.step = 1
        self.selection = 0


    def __upd_freq_all(self):
        self.disp.text(f'{self.freq[0]:011,d} hz', 10, 0)
        self.disp.text(f'{self.freq[1]:011,d} hz', 10, 10)
        self.disp.text(f'{self.freq[2]:011,d} hz', 10, 20)

    def __upd_out_status(self):
        self.disp.text('ON' if self.out_status[0] else 'OFF', 10, 50)
        self.disp.text('ON' if self.out_status[1] else 'OFF', 50, 50)
        self.disp.text('ON' if self.out_status[2] else 'OFF', 90, 50)

    def __upd_step(self):
        val = self.step
        if val >= 1_000_000:
            self.disp.text(f'Step: {val/1_000_000}Mhz', 10, 30)
        elif val >= 1000:
            self.disp.text(f'Step: {val/1000}Khz', 10, 30)
        else:
            self.disp.text(f'Step: {val}hz', 10, 30)

    def update(self):
        self.disp.fill(0)
        self.__upd_freq_all()
        self.__upd_out_status()
        self.__upd_step()
        if self.selection < 4:
            self.disp.ellipse(4, 3 + (self.selection * 10), 2, 2, 0xff)
        elif self.selection < 7:
            self.disp.ellipse(4 + ((self.selection - 4) * 40) , 53 , 2, 2, 0xff) # 4, 44, 84
        else:
            self.selection = 0
        self.disp.show()

