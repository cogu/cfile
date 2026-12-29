"""
Multi-line formatted initializers, brace spacing, and typedef_statement
"""
import cfile

C = cfile.CFactory()
code = C.sequence()

# Anonymous struct auto-wrapped by typedef_statement, with trailing member comments
cfg_struct = C.struct(None, members=[
    C.struct_member("name", C.type("char", const=True), pointer=True, comment="Device name"),
    C.struct_member("retries", "uint8_t", comment="Max retry count"),
    C.struct_member("key", "uint8_t", array=6),
    C.struct_member("scratch", "uint8_t", array=4),
])
code.append(C.typedef_statement("device_cfg_t", cfg_struct))
code.append(C.blank())

# Multi-line designated struct initializer with wrapped array grid and inline empty initializer
cfg_init = C.struct_initializer({
    "name": C.str_literal("sensor-1", escape=True),
    "retries": C.init_entry(3, comment="Default policy"),
    "key": C.array_initializer(
        ["0x10u", "0x20u", "0x30u", "0x40u", "0x50u", "0x60u"],
        items_per_line=4,
    ),
    "scratch": C.array_initializer([]),
})
code.append(C.declaration_statement(C.variable("default_cfg", "device_cfg_t", static=True, const=True), cfg_init))

writer = cfile.Writer(cfile.StyleOptions(
    break_before_braces=cfile.BreakBeforeBraces.ATTACH,
    indent_width=2,
    pointer_alignment=cfile.Alignment.RIGHT,
    initializer_brace_spaces=True,
))
print(writer.write_str(code))
