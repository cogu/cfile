"""
Function pointers, static inline functions, and variadic functions
"""
import cfile

C = cfile.CFactory()
code = C.sequence()

# Function pointer typedef
read_fn_t = C.typedef(
    "read_fn_t",
    C.function_pointer(
        return_type="int",
        params=[C.variable("data", "uint8_t", pointer=True)],
    ),
)
code.append(C.declaration_statement(read_fn_t))
code.append(C.blank())

# Struct containing function pointer members
driver_ops = C.struct("driver_ops_t", members=[
    C.struct_member(
        "read",
        C.function_pointer(return_type="int", params=[C.variable("buf", "uint8_t", pointer=True)]),
    ),
    C.function_pointer("reset", "void", const=True),
])
code.append(C.declaration_statement(driver_ops))
code.append(C.blank())

# Static inline helper function
buf_var = C.variable("buf", C.type("uint8_t", const=True), pointer=True)
read_u16 = C.function("read_u16", "uint16_t", static=True, inline=True, params=[buf_var])
code.append(C.declaration(read_u16, C.sequence(C.return_statement("((uint16_t)buf[0] << 8U) | buf[1]"))))
code.append(C.blank())

# Variadic function prototype
log_fn = C.function(
    "log_msg",
    "int",
    params=[C.variable("fmt", C.type("char", const=True), pointer=True)],
    variadic=True,
)
code.append(C.declaration_statement(log_fn))

style = cfile.StyleOptions(break_before_braces=cfile.BreakBeforeBraces.ATTACH)
writer = cfile.Writer(style)
print(writer.write_str(code))
