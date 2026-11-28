import os
from myhdl import block, always_seq, Signal, intbv, ResetSignal

# ১. সাব-মডিউল ১: ক্লক ডিভাইডার
@block
def clock_divider(clk, rst_n, tick):
    count = Signal(intbv(0, min=0, max=25_000_000))

    @always_seq(clk.posedge, reset=rst_n)
    def logic():
        if count == 24_999_999:
            count.next = 0
            tick.next = 1
        else:
            count.next = count + 1
            tick.next = 0

    return logic


# ২. সাব-মডিউল ২: LED টগল
@block
def led_toggler(clk, rst_n, enable, led):
    @always_seq(clk.posedge, reset=rst_n)
    def logic():
        if enable == 1:
            led.next = not led

    return logic


# ৩. TOP MODULE
@block
def cyclone_iv_top(clk, rst_n, led):
    w_tick = Signal(bool(0))

    u1 = clock_divider(clk, rst_n, w_tick)
    u2 = led_toggler(clk, rst_n, w_tick, led)

    return u1, u2


# ========================================================
# __main__ এর নিচে সবগুলো আলাদা module হিসেবে জেনারেট
# ========================================================
if __name__ == "__main__":
    clk    = Signal(bool(0))
    rst_n  = ResetSignal(1, active=0, isasync=True)
    w_tick = Signal(bool(0))
    led    = Signal(bool(0))

    # ১. আলাদা আলাদা মডিউল জেনারেট (কোনো স্ট্রিং লিখতে হবে না)
    clock_divider(clk, rst_n, w_tick).convert(hdl='Verilog', testbench=False)
    led_toggler(clk, rst_n, w_tick, led).convert(hdl='Verilog', testbench=False)
    cyclone_iv_top(clk, rst_n, led).convert(hdl='Verilog', testbench=False)