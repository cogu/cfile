"""Unit tests for initializers and string literals."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


class TestStringLiteral(unittest.TestCase):

    def test_basic_string(self):
        element = core.StringLiteral("Test")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, '"Test"')

    def test_raw_string(self):
        element = core.StringLiteral(r"Row1\nRow2\n")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, r'"Row1\nRow2\n"')


class TestMultiLineInitializersAndStrings(unittest.TestCase):

    def _capx_writer(self) -> cfile.Writer:
        return cfile.Writer(
            cfile.StyleOptions(
                indent_width=2,
                pointer_alignment=style.Alignment.RIGHT,
                type_qualifier_order=["type", "const", "volatile"],
                designated_initializer_spaces=True,
            )
        )

    def test_multiline_and_escaped_string_literals(self) -> None:
        C = cfile.CFactory()
        writer = self._capx_writer()

        # Escaping special chars, octal-safe NUL before digit, control bytes, and UTF-8 preservation
        escaped = C.str_literal('a\\b"c\td\r\n\x001\x00x\x1bå', escape=True)
        self.assertEqual(r'"a\\b\"c\td\r\n\0001\0x\033å"', writer.write_str(escaped))

        # Multi-line definition string array initializer (matching c-apx clang-format output)
        apx_def = 'APX/1.3\nN"SimpleClient"\nP"IsVehicleMoving"b:=0\nR"VehicleSpeed"S:=0\n'
        def_var = C.variable("m_definition_text", C.type("char", const=True), static=True, array=[])
        stmt = C.declaration_statement(def_var, C.str_literal(apx_def, escape=True, multiline=True))
        expected = "\n".join([
            "static char const m_definition_text[] =",
            '  "APX/1.3\\n"',
            '  "N\\"SimpleClient\\"\\n"',
            '  "P\\"IsVehicleMoving\\"b:=0\\n"',
            '  "R\\"VehicleSpeed\\"S:=0\\n";',
        ])
        self.assertEqual(expected, writer.write_str(stmt))

        # Sequence of pre-formatted chunks in single-line and multi-line modes
        inline_chunks = C.str_literal(["hello ", "world"], multiline=False)
        self.assertEqual('"hello " "world"', writer.write_str(inline_chunks))

    def test_array_initializers_rows_wrapping_and_comments(self) -> None:
        C = cfile.CFactory()
        writer = self._capx_writer()

        # Empty and inline initializers
        self.assertEqual("{0}", writer.write_str(C.array_initializer([])))
        self.assertEqual("{0u}", writer.write_str(C.array_initializer(["0u"], multiline=False)))

        # Grouped multi-byte port rows with trailing comments
        init_data = C.array_initializer([
            C.init_entry("0x14u", comment="[0] AmbientTemp := 20"),
            C.init_row(["0x20u", "0x03u"], comment="[1..2] EngineRpm := 800"),
        ])
        var = C.variable("m_provide_init_data", C.type("uint8_t", const=True), static=True, array="3u")
        expected_rows = "\n".join([
            "static uint8_t const m_provide_init_data[3u] = {",
            "  0x14u, // [0] AmbientTemp := 20",
            "  0x20u, 0x03u, // [1..2] EngineRpm := 800",
            "};",
        ])
        self.assertEqual(expected_rows, writer.write_str(C.declaration_statement(var, init_data)))

        # Wrapped byte grid (items_per_line=4) without trailing comma
        blob = C.array_initializer(
            [f"0x{i:02X}u" for i in range(6)],
            items_per_line=4,
            trailing_comma=False,
        )
        blob_var = C.variable("m_blob", C.type("uint8_t", const=True), static=True, array=6)
        expected_blob = "\n".join([
            "static uint8_t const m_blob[6] = {",
            "  0x00u, 0x01u, 0x02u, 0x03u,",
            "  0x04u, 0x05u",
            "};",
        ])
        self.assertEqual(expected_blob, writer.write_str(C.declaration_statement(blob_var, blob)))

        # Array index designators
        sparse = C.array_initializer([
            C.init_entry("10u", designator=0),
            C.init_entry("42u", designator=7, comment="sentinel"),
        ])
        self.assertEqual(
            "\n".join(["{", "  [0] = 10u,", "  [7] = 42u, // sentinel", "}"]),
            writer.write_str(sparse),
        )

    def test_struct_initializers_positional_designated_and_nested(self) -> None:
        C = cfile.CFactory()
        writer = self._capx_writer()

        # StyleOptions.designated_initializer_spaces=True affects plain dict initializers too
        pt_var = C.variable("pt", "point_t")
        self.assertEqual(
            "point_t pt = {.x = 1, .y = 2};",
            writer.write_str(C.declaration_statement(pt_var, {"x": 1, "y": 2})),
        )

        # Nested multi-line struct initializer with inline {0u} and wrapped nested byte array
        desc_init = C.struct_initializer({
            "name": C.str_literal("RefProvider"),
            "major_version": 1,
            "minor_version": 3,
            "definition_data": C.init_entry("NULL", comment="No uncompressed text in ROM"),
            "has_definition_sha256": True,
            "definition_sha256": C.array_initializer(
                ["0x40u", "0x4Eu", "0x88u", "0x89u", "0x37u", "0x10u"],
                items_per_line=4,
            ),
            "signature_data": C.array_initializer(["0u"], multiline=False),
        })
        desc_var = C.variable("m_node_desc", "apx_static_node_desc_t", static=True, const=True)
        expected_desc = "\n".join([
            "static apx_static_node_desc_t const m_node_desc = {",
            '  .name = "RefProvider",',
            "  .major_version = 1,",
            "  .minor_version = 3,",
            "  .definition_data = NULL, // No uncompressed text in ROM",
            "  .has_definition_sha256 = true,",
            "  .definition_sha256 = {",
            "    0x40u, 0x4Eu, 0x88u, 0x89u,",
            "    0x37u, 0x10u,",
            "  },",
            "  .signature_data = {0u},",
            "};",
        ])
        self.assertEqual(expected_desc, writer.write_str(C.declaration_statement(desc_var, desc_init)))

    def test_empty_initializer_by_c_standard(self) -> None:
        C = cfile.CFactory()
        self.assertEqual(cfile.CStd.C89, cfile.CStd.C90)
        self.assertLess(cfile.CStd.C99, cfile.CStd.C11)
        self.assertLess(cfile.CStd.C11, cfile.CStd.C17)
        self.assertLess(cfile.CStd.C17, cfile.CStd.C23)

        arr = C.variable("buf", "uint8_t", array=4)
        rec = C.variable("cfg", "cfg_t")
        nested = C.variable("matrix", "int", array=[2, 2])

        # Default (C99) and all pre-C23 standards emit portable {0}
        for std in (cfile.CStd.C89, cfile.CStd.C90, cfile.CStd.C99, cfile.CStd.C11, cfile.CStd.C17):
            writer = cfile.Writer(cfile.StyleOptions(standard=std))
            self.assertEqual("uint8_t buf[4] = {0};", writer.write_str(C.declaration_statement(arr, [])))
            self.assertEqual("cfg_t cfg = {0};", writer.write_str(C.declaration_statement(rec, {})))
            self.assertEqual(
                "uint8_t buf[4] = {0};",
                writer.write_str(C.declaration_statement(arr, C.array_initializer([]))),
            )
            self.assertEqual(
                "cfg_t cfg = {0};",
                writer.write_str(C.declaration_statement(rec, C.struct_initializer([]))),
            )
            self.assertEqual(
                "int matrix[2][2] = {{0}, {0}};",
                writer.write_str(C.declaration_statement(nested, [[], []])),
            )
            self.assertEqual(
                "cfg_t cfg = {.sub={0}};",
                writer.write_str(C.declaration_statement(rec, {"sub": {}})),
            )

        # Default Writer() uses CStd.C99
        default_writer = cfile.Writer()
        self.assertEqual(cfile.CStd.C99, default_writer.style.standard)
        self.assertEqual("uint8_t buf[4] = {0};", default_writer.write_str(C.declaration_statement(arr, [])))

        # C23 emits standard empty {}
        c23_writer = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C23))
        self.assertEqual("uint8_t buf[4] = {};", c23_writer.write_str(C.declaration_statement(arr, [])))
        self.assertEqual("cfg_t cfg = {};", c23_writer.write_str(C.declaration_statement(rec, {})))
        self.assertEqual(
            "uint8_t buf[4] = {};",
            c23_writer.write_str(C.declaration_statement(arr, C.array_initializer([]))),
        )
        self.assertEqual(
            "cfg_t cfg = {};",
            c23_writer.write_str(C.declaration_statement(rec, C.struct_initializer([]))),
        )
        self.assertEqual(
            "int matrix[2][2] = {{}, {}};",
            c23_writer.write_str(C.declaration_statement(nested, [[], []])),
        )
        self.assertEqual(
            "cfg_t cfg = {.sub={}};",
            c23_writer.write_str(C.declaration_statement(rec, {"sub": {}})),
        )

    def test_initializer_brace_spaces(self) -> None:
        C = cfile.CFactory()
        spaced = cfile.Writer(cfile.StyleOptions(initializer_brace_spaces=True))
        spaced_desig = cfile.Writer(
            cfile.StyleOptions(
                indent_width=2,
                initializer_brace_spaces=True,
                designated_initializer_spaces=True,
            )
        )
        spaced_c23 = cfile.Writer(
            cfile.StyleOptions(
                initializer_brace_spaces=True,
                standard=cfile.CStd.C23,
            )
        )

        arr = C.variable("vals", "int", array=2)
        matrix = C.variable("m", "int", array=[2, 2])
        pt = C.variable("pt", "point_t")

        # Plain list and nested list initializers
        self.assertEqual(
            "int vals[2] = { 1, 2 };",
            spaced.write_str(C.declaration_statement(arr, [1, 2])),
        )
        self.assertEqual(
            "int m[2][2] = { { 1, 2 }, { 3, 4 } };",
            spaced.write_str(C.declaration_statement(matrix, [[1, 2], [3, 4]])),
        )

        # Plain dict initializers with and without designated_initializer_spaces
        self.assertEqual(
            "point_t pt = { .x=1, .y=2 };",
            spaced.write_str(C.declaration_statement(pt, {"x": 1, "y": 2})),
        )
        self.assertEqual(
            "point_t pt = { .x = 1, .y = 2 };",
            spaced_desig.write_str(C.declaration_statement(pt, {"x": 1, "y": 2})),
        )

        # Empty initializers: { 0 } before C23, {} in C23
        self.assertEqual("int vals[2] = { 0 };", spaced.write_str(C.declaration_statement(arr, [])))
        self.assertEqual("point_t pt = { 0 };", spaced.write_str(C.declaration_statement(pt, {})))
        self.assertEqual("{ 0 }", spaced.write_str(C.array_initializer([])))
        self.assertEqual("int vals[2] = {};", spaced_c23.write_str(C.declaration_statement(arr, [])))
        self.assertEqual("{}", spaced_c23.write_str(C.array_initializer([])))

        # Inline core.Initializer (including block comment)
        self.assertEqual(
            "{ 1, 2 }",
            spaced.write_str(C.array_initializer([1, 2], multiline=False)),
        )
        self.assertEqual(
            "{ .x = 1, .y = 2 }",
            spaced.write_str(C.struct_initializer({"x": 1, "y": 2}, multiline=False)),
        )
        self.assertEqual(
            "{ 1 /* first */ }",
            spaced.write_str(
                C.array_initializer([C.init_entry(1, comment=C.block_comment("first"))], multiline=False)
            ),
        )

        # Multi-line core.Initializer keeps outer braces unpadded while padding nested inline initializers
        nested_init = C.struct_initializer({
            "pair": C.array_initializer([1, 2], multiline=False),
            "empty": C.array_initializer([]),
        })
        expected_multiline = "\n".join([
            "{",
            "  .pair = { 1, 2 },",
            "  .empty = { 0 },",
            "}",
        ])
        self.assertEqual(expected_multiline, spaced_desig.write_str(nested_init))


if __name__ == '__main__':
    unittest.main()
