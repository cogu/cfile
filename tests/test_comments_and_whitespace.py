"""Unit tests for comments, lines, and whitespace."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


class TestWhitespace(unittest.TestCase):

    def test_write_blank(self):
        element = core.Blank()
        writer = cfile.Writer()
        output = writer.write_str_elem(element)
        self.assertEqual(output, "")

    def test_write_white_space(self):
        element = core.Whitespace(4)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "    ")


class TestComment(unittest.TestCase):

    def test_line_comment(self):
        element = core.LineComment("Comment")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "// Comment")

    def test_line_comment_zero_margin_and_padding(self):
        C = cfile.CFactory()
        line = C.line([
            C.statement(C.declaration(C.variable("x", "int"))),
            C.line_comment("comment-text", padding=0, margin=0),
        ])
        writer = cfile.Writer()
        self.assertEqual("int x;//comment-text", writer.write_str_elem(line))

    def test_line_comment_multi_line_and_absolute_positioning(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        multi = C.line_comment(["Line 1", "Line 2"], padding=4, absolute=True)
        self.assertEqual("    // Line 1\n    // Line 2", writer.write_str_elem(multi))

        code = C.sequence([
            [C.statement("int a = 1"), C.line_comment("aligned", padding=20, absolute=True)],
            [C.statement("int longer_var = 2"), C.line_comment("aligned", padding=20, absolute=True)],
            [C.statement("int very_long_variable_name = 3"), C.line_comment("fallback", padding=20, absolute=True)],
        ])
        expected = "\n".join([
            "int a = 1;          // aligned",
            "int longer_var = 2; // aligned",
            "int very_long_variable_name = 3; // fallback",
        ])
        self.assertEqual(expected, writer.write_str(code))

    def test_single_line_block_comment(self):
        element = core.BlockComment("Comment")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "/* Comment */")

    def test_multi_line_block_comment(self):
        comment = """Line 1
Line 2
Line 3
Line 4"""
        element = core.BlockComment(comment)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        expected = """/* Line 1
   Line 2
   Line 3
   Line 4 */"""
        self.assertEqual(expected, output)

    def test_multi_line_block_comment_absolute_padding(self):
        C = cfile.CFactory()
        comment = C.block_comment(["comment line 1", "comment line 2"], padding=6, absolute=True)
        writer = cfile.Writer()
        expected = "\n".join([
            "      /* comment line 1",
            "         comment line 2 */",
        ])
        self.assertEqual(expected, writer.write_str_elem(comment))

    def test_block_comment_with_user_defined_width_and_line_start__str_input(self):
        comment = """Line 1
Line 2
Line 3
Line 4"""
        element = core.BlockComment(comment, width=10, line_start="* ")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        expected = """/**********
* Line 1
* Line 2
* Line 3
* Line 4
***********/"""
        self.assertEqual(expected, output)

    def test_block_comment_with_user_defined_width_and_line_start__list_input(self):
        comment = ["Line 1", "Line 2", "Line 3", "Line 4"]
        element = core.BlockComment(comment, width=10, line_start="* ")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element, trim_end=False)
        expected = """/**********
* Line 1
* Line 2
* Line 3
* Line 4
***********/
"""
        self.assertEqual(expected, output)


class TestLine(unittest.TestCase):

    def test_str_line(self):
        element = core.Line("Any code expression")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element, trim_end=False)
        self.assertEqual(output, "Any code expression\n")

    def test_statement_with_comment(self):
        element = core.Line([core.Statement(core.Declaration(core.Variable("value", "int"))),
                             core.LineComment("Comment")])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element, trim_end=False)
        self.assertEqual(output, "int value; // Comment\n")


class TestMemberTrailingCommentsAndBlockCommentWhitespace(unittest.TestCase):

    def test_trailing_comments_on_enum_struct_and_union_members(self) -> None:
        C = cfile.CFactory()
        attach_w = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))

        color_enum = C.enum("color_tag", [
            C.enum_member("COLOR_RED", 0, comment=C.line_comment("Red color", padding=20, absolute=True)),
            C.enum_member("COLOR_GREEN", comment=C.line_comment("Green color", padding=20, absolute=True)),
            C.enum_member("COLOR_BLUE", comment=C.line_comment("Blue color", padding=20, absolute=True)),
        ])
        expected_enum = "\n".join([
            "typedef enum color_tag {",
            "    COLOR_RED = 0,  // Red color",
            "    COLOR_GREEN,    // Green color",
            "    COLOR_BLUE      // Blue color",
            "} color_t;",
        ])
        self.assertEqual(
            expected_enum,
            attach_w.write_str(C.typedef_statement("color_t", C.declaration(color_enum))),
        )

        frame = C.struct("frame_tag")
        frame.make_member("id", "uint32_t", comment="CAN ID")
        frame.make_member("dlc", "uint8_t", bit_width=4, comment=C.block_comment("4-bit length"))
        expected_struct = "\n".join([
            "struct frame_tag {",
            "    uint32_t id; // CAN ID",
            "    uint8_t dlc : 4; /* 4-bit length */",
            "};",
        ])
        self.assertEqual(expected_struct, attach_w.write_str(C.declaration_statement(frame)))

        raw_u = C.union("word_u")
        raw_u.make_member("u16", "uint16_t", comment="16-bit view")
        raw_u.make_member("bytes", "uint8_t", array=2, comment="byte view")
        expected_union = "\n".join([
            "union word_u {",
            "    uint16_t u16; // 16-bit view",
            "    uint8_t bytes[2]; // byte view",
            "};",
        ])
        self.assertEqual(expected_union, attach_w.write_str(C.declaration_statement(raw_u)))

    def test_banner_block_comment_trims_blank_line_trailing_spaces(self) -> None:
        C = cfile.CFactory()
        writer = cfile.Writer()
        banner = C.block_comment(
            ["\\file demo.h", "", "Copyright (c) 2026"],
            width=10,
            line_start=" * ",
        )
        expected = "\n".join([
            "/**********",
            " * \\file demo.h",
            " *",
            " * Copyright (c) 2026",
            "***********/",
        ])
        self.assertEqual(expected, writer.write_str(banner))


if __name__ == '__main__':
    unittest.main()
