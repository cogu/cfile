"""
C99 restrict pointers, C11 _Atomic qualifier, storage classes, and static assertions
"""
import cfile

C = cfile.CFactory()
code = C.sequence()

# C99 restrict pointer parameters (e.g. memcpy-style signature)
copy_fn = C.function("copy_bytes", C.type("void", pointer=True))
copy_fn.make_param("dst", "void", pointer=True, restrict=True)
copy_fn.make_param("src", C.type("void", const=True), pointer=True, restrict=True)
copy_fn.make_param("len", "size_t")
code.append(C.declaration_statement(copy_fn))
code.append(C.blank())

# C11 _Atomic qualifier, register hint, and thread-local storage
code.append(C.declaration_statement(C.variable("packet_count", "uint32_t", atomic=True), 0))
code.append(C.declaration_statement(C.variable("last_err", "int", static=True, thread_local=True), 0))
code.append(C.declaration_statement(C.variable("idx", "size_t", register=True), 0))
code.append(C.blank())

# Compile-time assertion with message
code.append(C.static_assert("sizeof(uint32_t) == 4", "uint32_t must be 4 bytes"))

writer = cfile.Writer(cfile.StyleOptions(
    pointer_alignment=cfile.Alignment.RIGHT,
    standard=cfile.CStd.C11,
))
print(writer.write_str(code))
