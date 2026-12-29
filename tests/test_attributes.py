"""Unit tests for portable C23 and GCC/Clang attributes."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


class TestAttributes(unittest.TestCase):

    def test_portable_attributes_switch_between_gcc_and_c23(self) -> None:
        C = cfile.CFactory()
        c99_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C99))
        c23_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C23))

        # nodiscard (with and without reason) on Function
        init_fn = C.function("init", "int", static=True, attributes=C.attr_nodiscard("check rc"))
        self.assertEqual(
            "__attribute__((warn_unused_result)) static int init(void);",
            c99_w.write_str(C.declaration_statement(init_fn)),
        )
        self.assertEqual(
            '[[nodiscard("check rc")]] static int init(void);',
            c23_w.write_str(C.declaration_statement(init_fn)),
        )

        plain_nd = C.function("check", "bool", attributes=C.attr_nodiscard())
        self.assertEqual("__attribute__((warn_unused_result)) bool check(void);", c99_w.write_str(
            C.declaration_statement(plain_nd)
        ))
        self.assertEqual("[[nodiscard]] bool check(void);", c23_w.write_str(C.declaration_statement(plain_nd)))

        # maybe_unused on function and parameter, plus noreturn
        helper = C.function("helper", "void", static=True, attributes=C.attr_maybe_unused())
        helper.make_param("ctx", "void", pointer=True, attributes=C.attr_maybe_unused())
        self.assertEqual(
            "__attribute__((unused)) static void helper(__attribute__((unused)) void* ctx);",
            c99_w.write_str(C.declaration_statement(helper)),
        )
        self.assertEqual(
            "[[maybe_unused]] static void helper([[maybe_unused]] void* ctx);",
            c23_w.write_str(C.declaration_statement(helper)),
        )

        panic = C.function("panic", "void", attributes=C.attr_noreturn())
        self.assertEqual("__attribute__((noreturn)) void panic(void);", c99_w.write_str(C.declaration_statement(panic)))
        self.assertEqual("[[noreturn]] void panic(void);", c23_w.write_str(C.declaration_statement(panic)))

        # deprecated with and without reason on function, typedef, and struct
        old_fn = C.function("old_api", "void", attributes=C.attr_deprecated("use new_api"))
        self.assertEqual(
            '__attribute__((deprecated("use new_api"))) void old_api(void);',
            c99_w.write_str(C.declaration_statement(old_fn)),
        )
        self.assertEqual(
            '[[deprecated("use new_api")]] void old_api(void);',
            c23_w.write_str(C.declaration_statement(old_fn)),
        )

        old_td = C.typedef_statement("old_t", "int", attributes=C.attr_deprecated())
        self.assertEqual("__attribute__((deprecated)) typedef int old_t;", c99_w.write_str(old_td))
        self.assertEqual("[[deprecated]] typedef int old_t;", c23_w.write_str(old_td))

        # fallthrough inside switch
        sw = C.switch(
            "state",
            C.sequence([
                C.switch_label(0),
                C.statement(C.attr_fallthrough()),
                C.switch_default(),
                C.break_statement(),
            ]),
        )
        self.assertIn("__attribute__((fallthrough));", c99_w.write_str(sw))
        self.assertIn("[[fallthrough]];", c23_w.write_str(sw))

    def test_gcc_embedded_and_explicit_c23_attributes_on_aggregates_and_vars(self) -> None:
        C = cfile.CFactory()
        attach_w = cfile.Writer(
            cfile.StyleOptions(
                break_before_braces=style.BreakBeforeBraces.ATTACH,
                indent_width=2,
            )
        )
        c23_attach_w = cfile.Writer(
            cfile.StyleOptions(
                break_before_braces=style.BreakBeforeBraces.ATTACH,
                indent_width=2,
                standard=cfile.CStd.C23,
            )
        )

        # Packed named struct: struct __attribute__((packed)) pkt { ... };
        pkt = C.struct("pkt", attributes=C.attr_packed())
        pkt.make_member("hdr", "uint8_t")
        pkt.make_member("val", "uint32_t", attributes=C.attr_aligned(4))
        expected_pkt = "\n".join([
            "struct __attribute__((packed)) pkt {",
            "  uint8_t hdr;",
            "  __attribute__((aligned(4))) uint32_t val;",
            "};",
        ])
        self.assertEqual(expected_pkt, attach_w.write_str(C.declaration_statement(pkt)))

        # Anonymous packed struct inside typedef_statement
        anon_pkt = C.struct(None, [C.struct_member("a", "uint8_t")], attributes=C.attr_packed())
        expected_td = "\n".join([
            "typedef struct __attribute__((packed)) {",
            "  uint8_t a;",
            "} anon_pkt_t;",
        ])
        self.assertEqual(expected_td, attach_w.write_str(C.typedef_statement("anon_pkt_t", anon_pkt)))

        # Union and Enum with attributes (GCC and C23)
        u = C.union("raw_u", [C.union_member("b", "uint8_t")], attributes=C.attr_packed())
        self.assertTrue(
            attach_w.write_str(C.declaration_statement(u)).startswith("union __attribute__((packed)) raw_u")
        )

        e = C.enum("legacy_e", ["A"], attributes=C.attr_deprecated("old"))
        self.assertTrue(
            c23_attach_w.write_str(C.declaration_statement(e)).startswith('enum [[deprecated("old")]] legacy_e')
        )

        # Multiple attributes, section, aligned (with/without arg), weak, format, explicit c23_attribute
        ro_var = C.variable(
            "cal_table",
            "uint8_t",
            const=True,
            array=64,
            attributes=[C.attr_section(".rodata.cal"), C.attr_aligned(16)],
        )
        self.assertEqual(
            '__attribute__((section(".rodata.cal"))) __attribute__((aligned(16))) const uint8_t cal_table[64] = {0};',
            attach_w.write_str(C.declaration_statement(ro_var, [])),
        )

        aligned_default = C.variable("buf", "uint8_t", array=8, attributes=C.attr_aligned())
        self.assertEqual(
            "__attribute__((aligned)) uint8_t buf[8];",
            attach_w.write_str(C.declaration_statement(aligned_default)),
        )

        log_fn = C.function(
            "my_log",
            "void",
            variadic=True,
            attributes=[C.attr_weak(), C.gcc_attribute("format", "printf", 1, 2)],
        )
        log_fn.make_param("fmt", C.type("char", const=True), pointer=True)
        self.assertEqual(
            "__attribute__((weak)) __attribute__((format(printf, 1, 2))) void my_log(const char* fmt, ...);",
            attach_w.write_str(C.declaration_statement(log_fn)),
        )

        explicit_c23 = C.struct("gnu_pkt", [C.struct_member("x", "uint8_t")], attributes=C.c23_attribute("gnu::packed"))
        self.assertTrue(
            attach_w.write_str(C.declaration_statement(explicit_c23)).startswith("struct [[gnu::packed]] gnu_pkt")
        )

    def test_attribute_validation(self) -> None:
        C = cfile.CFactory()
        with self.assertRaises(ValueError):
            core.Attribute("")
        with self.assertRaises(ValueError):
            core.Attribute("packed", syntax="msvc")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            C.variable("x", "int", attributes="packed")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            C.variable("x", "int", attributes=["packed"])  # type: ignore[list-item]

        a = C.variable("a", "int")
        b = C.variable("b", "int", attributes=C.attr_maybe_unused())
        with self.assertRaises(ValueError):
            C.multi_declaration(a, b)


if __name__ == '__main__':
    unittest.main()
