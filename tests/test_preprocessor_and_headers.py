"""Unit tests for preprocessor directives, macros, extern blocks, and headers."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


class TestPreprocessor(unittest.TestCase):

    def test_custom_directive(self):
        C = cfile.CFactory()
        element = C.directive("ident \"@(#)main.c\"")
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#ident "@(#)main.c"')

    def test_normal_include(self):
        C = cfile.CFactory()
        element = C.include_directive("path/to/file.h")
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#include "path/to/file.h"')

    def test_system_include(self):
        C = cfile.CFactory()
        element = C.include_directive("stdio.h", sys=True)
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#include <stdio.h>')

    def test_define_with_left_part_only(self):
        C = cfile.CFactory()
        element = C.define_directive("INCLUDE_GUARD")
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#define INCLUDE_GUARD')

    def test_define_with_left_and_right(self):
        C = cfile.CFactory()
        element = C.define_directive("MAX(a,b)", "int_max(a,b)")
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#define MAX(a,b) int_max(a,b)')

    def test_undef(self):
        C = cfile.CFactory()
        element = C.undef_directive("TEMP_MACRO")
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(element), '#undef TEMP_MACRO')

    def test_if_elif_else_endif(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(C.if_directive("VERSION >= 2")), '#if VERSION >= 2')
        self.assertEqual(writer.write_str_elem(C.elif_directive("VERSION == 1")), '#elif VERSION == 1')
        self.assertEqual(writer.write_str_elem(C.else_directive()), '#else')
        self.assertEqual(writer.write_str_elem(C.endif_directive()), '#endif')

    def test_ifdef_and_ifndef(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(C.ifdef_directive("IDENTIFIER")), '#ifdef IDENTIFIER')
        self.assertEqual(writer.write_str_elem(C.ifndef_directive("IDENTIFIER")), '#ifndef IDENTIFIER')

    def test_line_error_and_pragma_directives(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(C.line_directive(42)), '#line 42')
        self.assertEqual(writer.write_str_elem(C.line_directive(42, "gen.c")), '#line 42 "gen.c"')
        self.assertEqual(writer.write_str_elem(C.error_directive('"Unsupported"')), '#error "Unsupported"')
        self.assertEqual(writer.write_str_elem(C.warning_directive('"Deprecated"')), '#warning "Deprecated"')
        self.assertEqual(writer.write_str_elem(C.pragma_directive("once")), '#pragma once')

    def test_c23_and_extension_directives(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        self.assertEqual(writer.write_str_elem(C.include_next_directive("limits.h", sys=True)),
                         '#include_next <limits.h>')
        self.assertEqual(writer.write_str_elem(C.include_next_directive("local.h")),
                         '#include_next "local.h"')
        self.assertEqual(writer.write_str_elem(C.embed_directive("icon.png")),
                         '#embed "icon.png"')
        self.assertEqual(writer.write_str_elem(C.embed_directive("data.bin", sys=True, params="limit(256)")),
                         '#embed <data.bin> limit(256)')
        self.assertEqual(
            writer.write_str_elem(C.embed_directive("blob.bin", params=["limit(64)", "if_empty(0)"])),
            '#embed "blob.bin" limit(64) if_empty(0)'
        )
        self.assertEqual(writer.write_str_elem(C.elifdef_directive("FOO")), '#elifdef FOO')
        self.assertEqual(writer.write_str_elem(C.elifndef_directive("BAR")), '#elifndef BAR')

        code = C.sequence([
            C.ifdef_directive("PLATFORM_A"),
            C.define_directive("TARGET", 1),
            C.elifdef_directive("PLATFORM_B"),
            C.define_directive("TARGET", 2),
            C.elifndef_directive("NO_FALLBACK"),
            C.warning_directive('"Using fallback target"'),
            C.define_directive("TARGET", 0),
            C.endif_directive(),
        ])
        indented_writer = cfile.Writer(
            cfile.StyleOptions(
                indent_pp_directives=style.PPDirectiveIndent.AFTER_HASH,
                pp_indent_width=1,
            )
        )
        expected = "\n".join([
            "#ifdef PLATFORM_A",
            "# define TARGET 1",
            "#elifdef PLATFORM_B",
            "# define TARGET 2",
            "#elifndef NO_FALLBACK",
            '# warning "Using fallback target"',
            "# define TARGET 0",
            "#endif",
        ])
        self.assertEqual(expected, indented_writer.write_str(code))

    def test_pp_indent_after_hash_with_include_guard(self):
        C = cfile.CFactory()
        code = C.sequence([
            C.ifndef_directive("OS_MACRO_H"),
            C.define_directive("OS_MACRO_H"),
            C.blank(),
            C.ifdef_directive("_WIN32"),
            C.ifndef_directive("WIN32_LEAN_AND_MEAN"),
            C.define_directive("WIN32_LEAN_AND_MEAN"),
            C.endif_directive(),
            C.include_directive("Windows.h", sys=True),
            C.else_directive(),
            C.include_directive("unistd.h", sys=True),
            C.endif_directive(),
            [C.endif_directive(), C.line_comment("OS_MACRO_H")],
        ])
        opts = cfile.StyleOptions(
            indent_pp_directives=style.PPDirectiveIndent.AFTER_HASH,
            pp_indent_width=1,
        )
        writer = cfile.Writer(opts)
        expected = "\n".join([
            "#ifndef OS_MACRO_H",
            "#define OS_MACRO_H",
            "",
            "#ifdef _WIN32",
            "# ifndef WIN32_LEAN_AND_MEAN",
            "#  define WIN32_LEAN_AND_MEAN",
            "# endif",
            "# include <Windows.h>",
            "#else",
            "# include <unistd.h>",
            "#endif",
            "#endif // OS_MACRO_H",
        ])
        self.assertEqual(expected, writer.write_str(code))

    def test_pp_indent_before_hash(self):
        C = cfile.CFactory()
        code = C.sequence([
            C.ifdef_directive("FOO"),
            C.define_directive("BAR", 1),
            C.endif_directive(),
        ])
        opts = cfile.StyleOptions(
            indent_pp_directives=style.PPDirectiveIndent.BEFORE_HASH,
            pp_indent_width=2,
        )
        writer = cfile.Writer(opts)
        expected = "\n".join([
            "#ifdef FOO",
            "  #define BAR 1",
            "#endif",
        ])
        self.assertEqual(expected, writer.write_str(code))


class TestExtern(unittest.TestCase):

    def test_typical_cplusplus_check(self):
        code = core.Sequence()
        code.append(core.IfdefDirective("__cplusplus"))
        code.append(core.Line(core.Extern("C")))
        code.append(core.Line("{"))
        code.append(core.Line("}"))
        code.append([core.EndifDirective(), core.LineComment("__clpusplus")])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str(code)
        expected = """#ifdef __cplusplus
extern "C"
{
}
#endif // __clpusplus"""
        self.assertEqual(expected, output)


class TestMacrosAndHeaderErgonomics(unittest.TestCase):

    def test_function_like_and_multiline_define_directives(self):
        C = cfile.CFactory()
        writer = cfile.Writer()

        fn_macro = C.define_directive(
            "Rte_IsAvailable_Frame_temp",
            "((((data)->availabilityBitfield[0]) & (1U << 0U)) != 0U)",
            params=["data"],
        )
        self.assertEqual(
            "#define Rte_IsAvailable_Frame_temp(data) ((((data)->availabilityBitfield[0]) & (1U << 0U)) != 0U)",
            writer.write_str(fn_macro),
        )

        empty_params = C.define_directive("NOOP", "((void)0)", params=[])
        self.assertEqual("#define NOOP() ((void)0)", writer.write_str(empty_params))

        multi = C.define_directive(
            "Rte_SetAvailable_Frame_temp",
            [
                "((data)->availabilityBitfield[0] = ((available) ?",
                "    (uint8)((data)->availabilityBitfield[0] | (uint8)(1U << 0U)) :",
                "    (uint8)((data)->availabilityBitfield[0] & (uint8)(~(1U << 0U)))))",
            ],
            params=["data", "available"],
        )
        expected_multi = "\n".join([
            "#define Rte_SetAvailable_Frame_temp(data, available) \\",
            "    ((data)->availabilityBitfield[0] = ((available) ? \\",
            "        (uint8)((data)->availabilityBitfield[0] | (uint8)(1U << 0U)) : \\",
            "        (uint8)((data)->availabilityBitfield[0] & (uint8)(~(1U << 0U)))))",
        ])
        self.assertEqual(expected_multi, writer.write_str(multi))

        # Newline-delimited string produces the exact same output
        multi_str = C.define_directive(
            "Rte_SetAvailable_Frame_temp",
            "((data)->availabilityBitfield[0] = ((available) ?\n"
            "    (uint8)((data)->availabilityBitfield[0] | (uint8)(1U << 0U)) :\n"
            "    (uint8)((data)->availabilityBitfield[0] & (uint8)(~(1U << 0U)))))",
            params=["data", "available"],
        )
        self.assertEqual(expected_multi, writer.write_str(multi_str))

        # Single-line Element right-hand side (FunctionCall)
        call_macro = C.define_directive(
            "Rte_Read_P_DE",
            C.fn_call("Rte_Read_Swc_P_DE", ["data"]),
            params=["data"],
        )
        self.assertEqual(
            "#define Rte_Read_P_DE(data) Rte_Read_Swc_P_DE(data)",
            writer.write_str(call_macro),
        )

        # Multi-line do { ... } while (0) macro wrapper via Element (trailing ';' omitted)
        safe_free = C.define_directive(
            "SAFE_FREE",
            C.do_while(
                C.sequence([
                    C.statement(C.fn_call("free", "ptr")),
                    C.statement(C.assignment("(ptr)", "NULL")),
                ]),
                0,
            ),
            params=["ptr"],
        )
        attach_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_safe_free_attach = "\n".join([
            "#define SAFE_FREE(ptr) \\",
            "    do { \\",
            "        free(ptr); \\",
            "        (ptr) = NULL; \\",
            "    } while (0)",
        ])
        self.assertEqual(expected_safe_free_attach, attach_w.write_str(safe_free))

        expected_safe_free_allman = "\n".join([
            "#define SAFE_FREE(ptr) \\",
            "    do \\",
            "    { \\",
            "        free(ptr); \\",
            "        (ptr) = NULL; \\",
            "    } \\",
            "    while (0)",
        ])
        self.assertEqual(expected_safe_free_allman, writer.write_str(safe_free))

    def test_extern_body_and_header_guard(self):
        C = cfile.CFactory()
        body = C.sequence(C.declaration_statement(C.function("init", "void")))

        allman_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        attach_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))

        ext = C.extern("C", body)
        self.assertEqual(
            'extern "C"\n{\n    void init(void);\n}',
            allman_w.write_str(ext),
        )
        self.assertEqual(
            'extern "C" {\n    void init(void);\n}',
            attach_w.write_str(ext),
        )

        header = C.header_guard("MY_API_H", body, extern_c=True)
        expected_header_allman = "\n".join([
            "#ifndef MY_API_H",
            "#define MY_API_H",
            "",
            "#ifdef __cplusplus",
            'extern "C"',
            "{",
            "#endif",
            "",
            "void init(void);",
            "",
            "#ifdef __cplusplus",
            "}",
            '#endif // extern "C"',
            "",
            "#endif // MY_API_H",
        ])
        self.assertEqual(expected_header_allman, allman_w.write_str(header))

        expected_header_attach = "\n".join([
            "#ifndef MY_API_H",
            "#define MY_API_H",
            "",
            "#ifdef __cplusplus",
            'extern "C" {',
            "#endif",
            "",
            "void init(void);",
            "",
            "#ifdef __cplusplus",
            "}",
            '#endif // extern "C"',
            "",
            "#endif // MY_API_H",
        ])
        self.assertEqual(expected_header_attach, attach_w.write_str(header))

    def test_extern_c_guard_nested_empty_and_header_guard_includes(self) -> None:
        C = cfile.CFactory()
        attach_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))

        # Empty extern_c_guard produces a single blank line (not two)
        empty_guard = C.extern_c_guard([])
        expected_empty = "\n".join([
            "#ifdef __cplusplus",
            'extern "C" {',
            "#endif",
            "",
            "#ifdef __cplusplus",
            "}",
            '#endif // extern "C"',
        ])
        self.assertEqual(expected_empty, attach_w.write_str(empty_guard))

        # Nesting extern_c_guard inside header_guard does NOT wrap it in '{ ... }'
        nested = C.header_guard(
            "BAR_H",
            [
                C.include_directive("stdint.h", sys=True),
                C.blank(),
                C.extern_c_guard([C.declaration_statement(C.function("bar", "void"))]),
            ],
        )
        expected_nested = "\n".join([
            "#ifndef BAR_H",
            "#define BAR_H",
            "",
            "#include <stdint.h>",
            "",
            "#ifdef __cplusplus",
            'extern "C" {',
            "#endif",
            "",
            "void bar(void);",
            "",
            "#ifdef __cplusplus",
            "}",
            '#endif // extern "C"',
            "",
            "#endif // BAR_H",
        ])
        self.assertEqual(expected_nested, attach_w.write_str(nested))

        # Equivalent using header_guard(..., includes=[...], extern_c=True)
        with_includes = C.header_guard(
            "BAR_H",
            [C.declaration_statement(C.function("bar", "void"))],
            extern_c=True,
            includes=[C.include_directive("stdint.h", sys=True)],
        )
        self.assertEqual(expected_nested, attach_w.write_str(with_includes))

    def test_covariant_sequence_parameters_with_typed_lists(self) -> None:
        C = cfile.CFactory()
        writer = cfile.Writer()

        dims: list[int] = [15, 10]
        td = C.typedef("ArrArrD", "uint8", array=dims)
        self.assertEqual("typedef uint8 ArrArrD[15][10];", writer.write_str(C.declaration_statement(td)))

        members: list[core.StructMember] = [C.struct_member("a", "int"), C.struct_member("b", "int")]
        st = C.struct("pair_t", members=members)
        un = C.union("pair_u", members=members)
        self.assertIn("int a;", writer.write_str(C.declaration_statement(st)))
        self.assertIn("int b;", writer.write_str(C.declaration_statement(un)))

        params: list[core.Variable] = [C.variable("x", "int"), C.variable("y", "int")]
        fn = C.function("sum", "int", params=params)
        fp = C.function_pointer("sum_cb", "int", params=params)
        self.assertEqual("int sum(int x, int y);", writer.write_str(C.declaration_statement(fn)))
        self.assertEqual("int (*sum_cb)(int x, int y);", writer.write_str(C.declaration_statement(fp)))

        call_args: list[core.Variable] = params
        self.assertEqual("sum(x, y)", writer.write_str(C.fn_call(fn, call_args)))

    def test_typedef_statement_and_anonymous_aggregate_autowrap(self) -> None:
        C = cfile.CFactory()
        attach_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))

        self.assertEqual("typedef uint8_t uint8;", attach_w.write_str(C.typedef_statement("uint8", "uint8_t")))
        self.assertEqual(
            "typedef uint8_t matrix_t[4][8];",
            attach_w.write_str(C.typedef_statement("matrix_t", "uint8_t", array=[4, 8])),
        )

        # Anonymous struct auto-wraps in Declaration (no inner C.declaration needed)
        anon_struct = C.struct(None, [
            C.struct_member("vendorID", "uint16"),
            C.struct_member("moduleID", "uint16"),
        ])
        expected_anon = "\n".join([
            "typedef struct {",
            "    uint16 vendorID;",
            "    uint16 moduleID;",
            "} Std_VersionInfoType;",
        ])
        self.assertEqual(expected_anon, attach_w.write_str(C.typedef_statement("Std_VersionInfoType", anon_struct)))
        # Explicit C.declaration(anon_struct) continues to work identically
        self.assertEqual(
            expected_anon,
            attach_w.write_str(C.typedef_statement("Std_VersionInfoType", C.declaration(anon_struct))),
        )

        # Named struct still distinguishes tag reference vs inline definition
        named_struct = C.struct("os_task_tag", [C.struct_member("id", "int")])
        self.assertEqual(
            "typedef struct os_task_tag os_task_t;",
            attach_w.write_str(C.typedef_statement("os_task_t", named_struct)),
        )
        expected_named_inline = "\n".join([
            "typedef struct os_task_tag {",
            "    int id;",
            "} os_task_t;",
        ])
        self.assertEqual(
            expected_named_inline,
            attach_w.write_str(C.typedef_statement("os_task_t", C.declaration(named_struct))),
        )

        # Anonymous union/enum auto-wrap in Variable and StructMember too
        anon_union = C.union(members=[C.union_member("i", "int"), C.union_member("f", "float")])
        expected_var = "\n".join([
            "union {",
            "    int i;",
            "    float f;",
            "} val;",
        ])
        self.assertEqual(expected_var, attach_w.write_str(C.declaration_statement(C.variable("val", anon_union))))


if __name__ == '__main__':
    unittest.main()
