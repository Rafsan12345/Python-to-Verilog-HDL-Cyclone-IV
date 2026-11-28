from myhdl import block, always_seq, Signal, intbv, ResetSignal

@block
def led_blinker(clk, rst_n, led):
    # Cyclone IV-এর 50MHz ক্লকের জন্য ০.৫ সেকেন্ডের কাউন্টার
    counter = Signal(intbv(0, min=0, max=25_000_000))

    @always_seq(clk.posedge, reset=rst_n)
    def logic():
        if counter == 24_999_999:
            counter.next = 0
            led.next = not led
        else:
            counter.next = counter + 1

    return logic

clk = Signal(bool(0))
rst_n = ResetSignal(1, active=0, isasync=True)
led = Signal(bool(0))

# testbench=False দিলে অপ্রয়োজনীয় tb ফাইল তৈরি হবে না
led_blinker(clk, rst_n, led).convert(hdl='Verilog', testbench=False)
print("led_blinker.v তৈরি হয়েছে!")