from myhdl import block, always_seq, always_comb, Signal, intbv, ResetSignal

# ==========================================
# মডিউল ১: 50MHz ক্লক থেকে ১ সেকেন্ডের পালস তৈরি
# ==========================================
@block
def clock_divider(clk, rst_n, tick):
    count = Signal(intbv(0, min=0, max=50_000_000))

    @always_seq(clk.posedge, reset=rst_n)
    def logic():
        if count == 49_999_999:
            count.next = 0
            tick.next = 1
        else:
            count.next = count + 1
            tick.next = 0

    return logic


# ==========================================
# মডিউল ২: ০ থেকে ৩ পর্যন্ত কাউন্টার
# ==========================================
@block
def step_counter(clk, rst_n, enable, state):
    @always_seq(clk.posedge, reset=rst_n)
    def logic():
        if enable == 1:
            if state == 3:
                state.next = 0
            else:
                state.next = state + 1

    return logic


# ==========================================
# মডিউল ৩: কাউন্টারের মান অনুযায়ী ৪টি LED কন্ট্রোল
# ==========================================
@block
def led_decoder(state, leds):
    @always_comb
    def logic():
        if state == 0:
            leds.next = 0b0001
        elif state == 1:
            leds.next = 0b0010
        elif state == 2:
            leds.next = 0b0100
        else:
            leds.next = 0b1000

    return logic


# ==========================================
# TOP MODULE: সব মডিউলকে তার (Signal) দিয়ে যুক্ত করা
# ==========================================
@block
def cyclone_iv_top(clk, rst_n, leds):
    # ইন্টারনাল ওয়্যার (Verilog-এর wire এর মতো)
    w_tick  = Signal(bool(0))
    w_state = Signal(intbv(0, min=0, max=4))

    # মডিউলগুলোকে পোর্ট অনুযায়ী কানেক্ট করা (Verilog-এর .port(wire) এর মতো)
    u1_div     = clock_divider(clk=clk, rst_n=rst_n, tick=w_tick)
    u2_counter = step_counter(clk=clk, rst_n=rst_n, enable=w_tick, state=w_state)
    u3_decoder = led_decoder(state=w_state, leds=leds)

    # সবগুলো ইনস্ট্যান্স রিটার্ন করতে হবে
    return u1_div, u2_counter, u3_decoder


# ==========================================
# সরাসরি এক ফাইলে পুরো Verilog কোড জেনারেট করা
# ==========================================
if __name__ == "__main__":
    clk   = Signal(bool(0))
    rst_n = ResetSignal(1, active=0, isasync=True)
    leds  = Signal(intbv(0)[4:])  # 4-bit আউটপুট [3:0]

    top_inst = cyclone_iv_top(clk, rst_n, leds)
    top_inst.convert(hdl='Verilog', testbench=False)
    print("সফলভাবে 'cyclone_iv_top.v' তৈরি হয়েছে!")