"""
Header guard helper with extern "C" and multi-line function-like #define macros
"""
import cfile

C = cfile.CFactory()

includes = [
    C.include_directive("stdint.h", sys=True),
    C.include_directive("stdlib.h", sys=True),
]

body = C.sequence([
    C.define_directive("BIT_MASK", "(1U << (bit))", params=["bit"]),
    C.define_directive(
        "SET_FLAG",
        [
            "((reg) = ((en) ?",
            "    ((reg) | BIT_MASK(bit)) :",
            "    ((reg) & ~BIT_MASK(bit))))",
        ],
        params=["reg", "bit", "en"],
    ),
    C.define_directive(
        "SAFE_FREE",
        C.do_while(
            C.sequence([
                C.statement(C.fn_call("free", "ptr")),
                C.statement(C.assignment("(ptr)", "NULL")),
            ]),
            0,
        ),
        params=["ptr"],
    ),
    C.blank(),
    C.declaration_statement(C.function("api_init", "void")),
])

header = C.header_guard("API_HEADER_H", body, extern_c=True, includes=includes)

style = cfile.StyleOptions(break_before_braces=cfile.BreakBeforeBraces.ATTACH)
writer = cfile.Writer(style)
print(writer.write_str(header))
