import ast
import inspect

# হার্ডওয়্যার সিগন্যাল ও পোর্ট ডিফাইন করার জন্য স্বতন্ত্র ক্লাস
class Input:
    def __init__(self, width=1):
        self.width = width

class Output:
    def __init__(self, width=1, is_reg=True):
        self.width = width
        self.is_reg = is_reg

class Reg:
    def __init__(self, width=1, init_val=0):
        self.width = width
        self.init_val = init_val

# মূল Python-to-Verilog কম্পাইলার ইঞ্জিন
class VerilogGenerator(ast.NodeVisitor):
    def __init__(self, design_cls):
        self.design_cls = design_cls
        self.module_name = design_cls.__name__
        self.inputs = {}
        self.outputs = {}
        self.regs = {}
        self.seq_lines = []
        self.comb_lines = []
        self.current_block = None

        # ক্লাসের অ্যাট্রিবিউট থেকে পোর্ট এবং রেজিস্টার খুঁজে বের করা
        for name, val in design_cls.__dict__.items():
            if isinstance(val, Input):
                self.inputs[name] = val.width
            elif isinstance(val, Output):
                self.outputs[name] = (val.width, val.is_reg)
            elif isinstance(val, Reg):
                self.regs[name] = (val.width, val.init_val)

    def _width_str(self, width):
        return f"[{width-1}:0] " if width > 1 else ""

    def parse_expr(self, node):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
            return node.attr
        elif isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Constant):
            return str(node.value)
        elif isinstance(node, ast.BinOp):
            left = self.parse_expr(node.left)
            right = self.parse_expr(node.right)
            ops = {
                ast.Add: "+", ast.Sub: "-", ast.Mult: "*",
                ast.BitAnd: "&", ast.BitOr: "|", ast.BitXor: "^",
                ast.LShift: "<<", ast.RShift: ">>"
            }
            op = ops.get(type(node.op), "+")
            return f"({left} {op} {right})"
        elif isinstance(node, ast.UnaryOp):
            operand = self.parse_expr(node.operand)
            if isinstance(node.op, ast.Not):
                return f"!{operand}"
            elif isinstance(node.op, ast.Invert):
                return f"~{operand}"
        elif isinstance(node, ast.Compare):
            left = self.parse_expr(node.left)
            right = self.parse_expr(node.comparators[0])
            cmp_ops = {
                ast.Eq: "==", ast.NotEq: "!=",
                ast.Lt: "<", ast.LtE: "<=",
                ast.Gt: ">", ast.GtE: ">="
            }
            op = cmp_ops.get(type(node.ops[0]), "==")
            return f"({left} {op} {right})"
        elif isinstance(node, ast.BoolOp):
            op = " && " if isinstance(node.op, ast.And) else " || "
            vals = [self.parse_expr(v) for v in node.values]
            return f"({op.join(vals)})"
        return "0"

    def visit_Assign(self, node):
        target = self.parse_expr(node.targets[0])
        value = self.parse_expr(node.value)
        assign_op = "<=" if self.current_block == "seq" else "="
        line = f"            {target} {assign_op} {value};"
        if self.current_block == "seq":
            self.seq_lines.append(line)
        else:
            self.comb_lines.append(line)

    def visit_If(self, node):
        cond = self.parse_expr(node.test)
        target_list = self.seq_lines if self.current_block == "seq" else self.comb_lines
        target_list.append(f"        if {cond} begin")
        for stmt in node.body:
            self.visit(stmt)
        target_list.append("        end")
        if node.orelse:
            target_list.append("        else begin")
            for stmt in node.orelse:
                self.visit(stmt)
            target_list.append("        end")

    def build(self):
        # সিকোয়েনশিয়াল লজিক (Clocked) পার্স করা
        if hasattr(self.design_cls, "sequential"):
            self.current_block = "seq"
            src = inspect.getsource(self.design_cls.sequential)
            tree = ast.parse(src.lstrip())
            for stmt in tree.body[0].body:
                self.visit(stmt)

        # কম্বিনেশনাল লজিক (Unclocked) পার্স করা
        if hasattr(self.design_cls, "combinational"):
            self.current_block = "comb"
            src = inspect.getsource(self.design_cls.combinational)
            tree = ast.parse(src.lstrip())
            for stmt in tree.body[0].body:
                self.visit(stmt)

        # Verilog কোড গঠন
        ports_list = list(self.inputs.keys()) + list(self.outputs.keys())
        v = [f"module {self.module_name} ("]
        v.append("    " + ",\n    ".join(ports_list))
        v.append(");\n")

        for name, w in self.inputs.items():
            v.append(f"    input  wire {self._width_str(w)}{name};")
        for name, (w, is_reg) in self.outputs.items():
            kind = "reg " if is_reg else "wire"
            v.append(f"    output {kind} {self._width_str(w)}{name};")
        v.append("")

        for name, (w, _) in self.regs.items():
            v.append(f"    reg {self._width_str(w)}{name};")
        v.append("")

        if self.seq_lines:
            v.append("    always @(posedge clk or negedge rst_n) begin")
            v.append("        if (!rst_n) begin")
            for name, (w, is_reg) in self.outputs.items():
                if is_reg:
                    v.append(f"            {name} <= {w}'d0;")
            for name, (w, init_val) in self.regs.items():
                v.append(f"            {name} <= {w}'d{init_val};")
            v.append("        end else begin")
            v.extend(self.seq_lines)
            v.append("        end")
            v.append("    end\n")

        if self.comb_lines:
            v.append("    always @(*) begin")
            v.extend(self.comb_lines)
            v.append("    end\n")

        v.append("endmodule")
        return "\n".join(v)


# ==============================================================================
# উদাহরণ: আপনার নিজের যেকোনো হার্ডওয়্যার মডিউল এভাবে Python ক্লাস হিসেবে লিখুন
# ==============================================================================
class CycloneIV_PWM_Controller:
    # পোর্ট এবং বিট-উইডথ ডিফাইন করুন
    clk      = Input(width=1)
    rst_n    = Input(width=1)
    duty     = Input(width=8)     # 8-bit PWM ডিউটি সাইকেল ইনপুট (0-255)
    pwm_out  = Output(width=1, is_reg=True)
    
    # ইন্টারনাল রেজিস্টার
    counter  = Reg(width=8, init_val=0)

    # ক্লকড লজিক (always @(posedge clk))
    def sequential(self):
        if self.counter == 255:
            self.counter = 0
        else:
            self.counter = self.counter + 1

        if self.counter < self.duty:
            self.pwm_out = 1
        else:
            self.pwm_out = 0


if __name__ == "__main__":
    gen = VerilogGenerator(CycloneIV_PWM_Controller)
    verilog_code = gen.build()

    filename = f"{CycloneIV_PWM_Controller.__name__}.v"
    with open(filename, "w") as f:
        f.write(verilog_code)

    print(f"'{filename}' ফাইলটি সফলভাবে জেনারেট হয়েছে:\n")
    print(verilog_code)