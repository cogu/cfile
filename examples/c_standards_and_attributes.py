"""
Rendering the same C code sequence under CStd.C11 (GCC attributes) and CStd.C23
"""
import cfile

C = cfile.CFactory()
code = C.sequence()

# Packed struct (GCC attribute) with anonymous typedef shorthand
pkt = C.struct(
    None,
    members=[
        C.struct_member("tag", "uint8_t"),
        C.struct_member("value", "uint32_t"),
    ],
    attributes=C.attr_packed(),
)
code.append(C.typedef_statement("pkt_t", pkt))
code.append(C.static_assert("sizeof(pkt_t) == 5"))
code.append(C.blank())

# Thread-local variable with an empty aggregate initializer
code.append(C.declaration_statement(C.variable("rx_pkt", "pkt_t", static=True, thread_local=True), []))
code.append(C.blank())

# Portable attributes on functions and parameters
init_fn = C.function("pkt_init", "int", attributes=C.attr_nodiscard("check status"))
init_fn.make_param("ctx", "void", pointer=True, attributes=C.attr_maybe_unused())
code.append(C.declaration_statement(init_fn))

legacy_fn = C.function("pkt_reset_old", "void", attributes=C.attr_deprecated("use pkt_init"))
code.append(C.declaration_statement(legacy_fn))

c11_writer = cfile.Writer(cfile.StyleOptions(
    break_before_braces=cfile.BreakBeforeBraces.ATTACH,
    standard=cfile.CStd.C11,
))
c23_writer = cfile.Writer(cfile.StyleOptions(
    break_before_braces=cfile.BreakBeforeBraces.ATTACH,
    standard=cfile.CStd.C23,
))

print("/* === CStd.C11 === */")
print(c11_writer.write_str(code))
print()
print("/* === CStd.C23 === */")
print(c23_writer.write_str(code))
