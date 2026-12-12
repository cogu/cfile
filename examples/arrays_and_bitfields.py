"""
Multi-dimensional, unsized, and symbolic arrays, multi-level pointers, and bit-fields
"""
import cfile

C = cfile.CFactory()
code = C.sequence()

# Multi-dimensional typedef and unsized extern table
code.append(C.declaration_statement(C.typedef("matrix_t", "uint8_t", array=[4, 8])))
code.append(C.declaration_statement(C.variable("lookup_table", "uint8_t", const=True, extern=True, array=[])))
code.append(C.declaration_statement(C.variable("label", "char", array="MAX_LABEL_LEN")))
code.append(C.blank())

# Multi-level pointer and volatile register pointer
code.append(C.declaration_statement(C.variable("buf_out", C.type("uint8_t", const=True), pointer=2)))
code.append(C.declaration_statement(C.variable("hw_reg", "uint32_t", volatile=True, pointer=True, const=True)))
code.append(C.blank())

# Struct with bit-fields and flexible array member
packet = C.struct("packet_t", members=[
    C.struct_member("enabled", "uint32_t", bit_width=1),
    C.struct_member("priority", "uint32_t", bit_width=3),
    C.struct_member("length", "uint32_t", bit_width=12),
    C.struct_member("payload", "uint8_t", array=[]),
])
code.append(C.declaration_statement(packet))

style = cfile.StyleOptions(break_before_braces=cfile.BreakBeforeBraces.ATTACH)
writer = cfile.Writer(style)
print(writer.write_str(code))
