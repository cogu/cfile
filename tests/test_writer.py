"""Unit tests for writer class"""

# noqa D101
# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core # noqa E402
import cfile.style as style # noqa E402
import cfile # noqa E402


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


class TestTypeDeclarations(unittest.TestCase):
    def test_basic_int(self):
        element = core.Declaration(core.Type("int"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int")

    def test_const_int(self):
        element = core.Declaration(core.Type("int", const=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int")

    def test_basic_int_ptr_left_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int*")

    def test_basic_int_ptr_right_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *")

    def test_basic_int_ptr_middle_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *")

    def test_const_int_ptr_left_align(self):
        element = core.Declaration(core.Type("int", const=True, pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int*")

    def test_const_int_ptr_right_align(self):
        element = core.Declaration(core.Type("int", const=True, pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int *")

    def test_nested_ptr_to_int_ptr__left_align(self):
        element = core.Declaration(core.Type(core.Type("int", pointer=True), pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int**")


class TestVariableInstance(unittest.TestCase):

    def test_writing_variable_instance_will_only_produce_its_name(self):
        element = core.Variable("value", "int")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "value")

    def test_str_helper_returns_identifier_name(self):
        var = core.Variable("value", "int")
        member = core.StructMember("field", "int")
        func = core.Function("compute", "int")
        typedef = core.TypeDef("my_int_t", "int")
        self.assertEqual(f"{var} > 0", "value > 0")
        self.assertEqual(f"{var}.{member}", "value.field")
        self.assertEqual(str(func), "compute")
        self.assertEqual(str(typedef), "my_int_t")


class TestVariableDeclaration(unittest.TestCase):

    def test_declare_int_variable_from_string_type_name(self):
        element = core.Declaration(core.Variable("value", "int"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int value")

    def test_declaration_statement_shorthand(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        var = C.variable("count", "int")
        self.assertEqual("int count;", writer.write_str_elem(C.declaration_statement(var)))
        self.assertEqual("int count = 42;", writer.write_str_elem(C.declaration_statement(var, 42)))

    def test_declare_int_variable(self):
        element = core.Declaration(core.Variable("value", core.Type("int")))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int value")

    def test_type_is_const_int(self):
        element = core.Declaration(core.Variable("value", core.Type("int", const=True)))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int value")

    def test_type_is_int_ptr(self):
        element = core.Declaration(core.Variable("value", core.Type("int", pointer=True)))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int* value")

    def test_type_is_int_ptr__right_align(self):
        element = core.Declaration(core.Variable("value", core.Type("int", pointer=True)))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *value")

    def test_type_is_int__var_is_ptr(self):
        element = core.Declaration(core.Variable("value", core.Type("int"), pointer=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int* value")

    def test_type_is_int__var_is_ptr__right_align(self):
        element = core.Declaration(core.Variable("value", core.Type("int"), pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *value")

    def test_type_is_int_ptr__var_is_ptr__left_align(self):
        element = core.Declaration(core.Variable("value", core.Type("int", pointer=True), pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int** value")

    def test_type_is_int_ptr__var_is_ptr__right_align(self):
        element = core.Declaration(core.Variable("value", core.Type("int", pointer=True), pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int **value")

    def test_type_is_str_containing_ptr__var_is_ptr___left_align(self):
        element = core.Declaration(core.Variable("value", "int*", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int** value")

    def test_type_is_str_containing_ptr__var_is_ptr__right_align(self):
        # Manually adding '*' to the data type name is highly discouraged.
        # It causes very strange formatting.
        element = core.Declaration(core.Variable("value", "int*", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int* *value")

    def test_type_is_int__var_is_const_ptr__left_align(self):
        element = core.Declaration(core.Variable("value", core.Type("int"), const=True, pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int* const value")

    def test_type_is_const_int_ptr__var_is_const_ptr__left_align(self):
        element = core.Declaration(core.Variable("value",
                                                 core.Type("int", const=True, pointer=True),
                                                 const=True,
                                                 pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int** const value")

    def test_type_is_const_int_ptr__var_is_const_ptr__right_align(self):
        element = core.Declaration(core.Variable("value",
                                                 core.Type("int", const=True, pointer=True),
                                                 const=True,
                                                 pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int **const value")


class TestFunctionDeclaration(unittest.TestCase):

    def test_void_no_args(self):
        element = core.Declaration(core.Function("my_func", "void"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "void my_func(void)")

    def test_extern_void_no_args(self):
        element = core.Declaration(core.Function("my_func", "void", extern=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "extern void my_func(void)")

    def test_static_void_no_args(self):
        element = core.Declaration(core.Function("my_func", "void", static=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "static void my_func(void)")

    def test_int_ptr_no_args(self):
        element = core.Declaration(core.Function("my_func", core.Type("int", pointer=True)))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int* my_func(void)")

    def test_void_int_arg_using_make_param(self):
        element = core.Declaration(core.Function("my_func", "void").make_param("arg1", "int"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "void my_func(int arg1)")

    def test_void_int_arg_using_append(self):
        element = core.Declaration(core.Function("my_func", "void").append(core.Variable("arg1", "int")))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "void my_func(int arg1)")

    def test_void_int_arg_using_params_arg(self):
        element = core.Declaration(core.Function("my_func", "void", params=[core.Variable("arg1", "int")]))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "void my_func(int arg1)")

    def test_int_func_with_int_arg_and_char_double_ptr_arg(self):
        func = core.Function("main", "int")
        func.make_param("argc", "int").make_param("argv", core.Type(core.Type("char", pointer=True), pointer=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(func))
        self.assertEqual(output, "int main(int argc, char** argv)")

    def test_function_declaration_with_body_content(self):
        C = cfile.CFactory()
        func = C.function("add", "int", params=[C.variable("a", "int"), C.variable("b", "int")])
        body = C.sequence(C.return_statement("a + b"))
        decl = C.declaration(func, body)

        allman_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        expected_allman = "\n".join(["int add(int a, int b)", "{", "    return a + b;", "}"])
        self.assertEqual(expected_allman, allman_writer.write_str_elem(decl))

        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_attach = "\n".join(["int add(int a, int b) {", "    return a + b;", "}"])
        self.assertEqual(expected_attach, attach_writer.write_str_elem(decl))


class TestAssignment(unittest.TestCase):

    def test_assign_var(self):
        a_var = core.Variable("a", "int")
        element = core.Assignment(a_var, 0)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "a = 0")


class TestStatement(unittest.TestCase):

    def test_int_variable_declaration(self):
        element = core.Statement(core.Declaration(core.Variable("a", "int")))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int a;")

    def test_int_variable_declaration_with_initializer(self):
        element = core.Statement(core.Declaration(core.Variable("a", "int"), 0))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int a = 0;")

    def test_struct_ref_variable_declaration(self):
        struct_type = core.Struct("record_t")
        element = core.Statement(core.Declaration(core.Variable("a", struct_type)))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "struct record_t a;")

    def test_struct_with_int_initializer(self):
        struct_type = core.Struct("record_t")
        element = core.Statement(core.Declaration(core.Variable("a", struct_type), [0, 0]))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "struct record_t a = {0, 0};")

    def test_struct_ref_with_int_initializer(self):
        struct_type = core.Struct("record_tag")
        typedef = core.TypeDef("record_t", struct_type)
        element = core.Statement(core.Declaration(core.Variable("a", typedef), [0, 0]))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "record_t a = {0, 0};")

    def test_const_str_var_with_str_literal_initializer(self):
        char_type = core.Type("char", const=True, pointer=True)
        element = core.Statement(core.Declaration(core.Variable("s", char_type), core.StringLiteral("Static Text")))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, 'const char* s = "Static Text";')

    def test_int_var_with_str_expression_initializer(self):
        element = core.Statement(core.Declaration(core.Variable("a", "int"), "DEFAULT_VAL"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int a = DEFAULT_VAL;")


class TestSequence(unittest.TestCase):

    def test_variable_declarations(self):
        seq = core.Sequence()
        seq.append(core.Statement(core.Declaration(core.Variable("a", "int", static=True))))
        seq.append(core.Statement(core.Declaration(core.Variable("b", core.Type("void", pointer=True), static=True))))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str(seq)
        expected = "static int a;\n" + "static void* b;"
        self.assertEqual(expected, output)

    def test_variable_declaration_and_comment_using_line_element(self):
        seq = core.Sequence()
        seq.append(core.Line([core.Statement(core.Declaration(core.Variable("a", "int"))),
                              core.BlockComment("Comment")]))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str(seq)
        expected = "int a; /* Comment */"
        self.assertEqual(expected, output)

    def test_variable_declaration_and_comment_using_python_list(self):
        seq = core.Sequence()
        seq.append([core.Statement(core.Declaration(core.Variable("a", "int"))), core.BlockComment("Comment")])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str(seq)
        expected = "int a; /* Comment */"
        self.assertEqual(expected, output)


class TestBlock(unittest.TestCase):

    def test_wrap_brace_after_function(self):
        seq = core.Sequence()
        seq.append(core.Declaration(core.Function("f")))
        seq.append(core.Sequence())
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        output = writer.write_str(seq)
        expected = "\n".join(["void f(void)", "{", "}"])
        self.assertEqual(expected, output)

    def test_attach_brace_to_function(self):
        seq = core.Sequence()
        seq.append(core.Declaration(core.Function("f")))
        seq.append(core.Sequence())
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        output = writer.write_str(seq)
        expected = "\n".join(["void f(void) {", "}"])
        self.assertEqual(expected, output)

    def test_variable_declarations(self):
        block = core.Sequence()
        block.append(core.Statement(core.Declaration(core.Variable("a", "int"))))
        block.append(core.Statement(core.Declaration(core.Variable("b", "int"))))
        block.append(core.Statement(core.Declaration(core.Variable("c", "int"))))
        writer = cfile.Writer(cfile.StyleOptions())
        expected = "\n".join(["{", "    int a;", "    int b;", "    int c;", "}"])
        output = writer.write_str_elem(block)
        self.assertEqual(expected, output)

    def test_function_definition(self):
        seq = core.Sequence()
        seq.append(core.Declaration(core.Function("add", "int").make_param("a", "int").make_param("b", "int")))
        body = core.Sequence()
        body.append(core.Statement("return a + b"))
        seq.append(body)
        allman_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        output = allman_writer.write_str(seq)
        expected = "\n".join(["int add(int a, int b)", "{", "    return a + b;", "}"])
        self.assertEqual(expected, output)
        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        output = attach_writer.write_str(seq)
        expected = "\n".join(["int add(int a, int b) {", "    return a + b;", "}"])
        self.assertEqual(expected, output)

    def test_struct_declaration_inside_block(self):
        outer = core.Sequence()
        inner = core.Sequence()
        outer.append(inner)
        struct = core.Struct("IntPair", members=[core.StructMember("first", "int"),
                                                 core.StructMember("second", "int")])
        inner.append(core.Statement(core.Declaration(struct)))
        allman_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        output = allman_writer.write_str(outer)
        expected = """{
    struct IntPair
    {
        int first;
        int second;
    };
}"""
        self.assertEqual(expected, output)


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


class TestFunctionCall(unittest.TestCase):

    def test_call_with_no_args(self):
        element = core.FunctionCall("f")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "f()")

    def test_call_with_one_arg(self):
        element = core.FunctionCall("f", args=[0])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "f(0)")

    def test_call_with_two_args_direct(self):
        element = core.FunctionCall("f", args=["i++", "enabled"])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "f(i++, enabled)")

    def test_call_with_two_args_chained(self):
        element = core.FunctionCall("f").append("i++").append("enabled")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "f(i++, enabled)")

    def test_call_using_function_object_no_args(self):
        C = cfile.CFactory()
        func = C.function("do_work", "void")
        element = C.fn_call(func)
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual("do_work()", writer.write_str_elem(element))

    def test_call_using_function_object_with_args(self):
        C = cfile.CFactory()
        func = C.function("add", "int", params=[C.variable("a", "int"), C.variable("b", "int")])
        x_var = C.variable("x", "int")
        element = C.fn_call(func, [x_var, 10])
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual("add(x, 10)", writer.write_str_elem(element))

    def test_call_using_function_object_wrong_arg_count_raises(self):
        C = cfile.CFactory()
        func = C.function("add", "int", params=[C.variable("a", "int"), C.variable("b", "int")])
        with self.assertRaises(ValueError):
            C.fn_call(func)
        with self.assertRaises(ValueError):
            C.fn_call(func, 1)
        with self.assertRaises(ValueError):
            C.fn_call(func, [1, 2, 3])


class TestFunctionReturn(unittest.TestCase):

    def test_int(self):
        element = core.FunctionReturn(0)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "return 0")

    def test_float(self):
        element = core.FunctionReturn(0.0)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "return 0.0")

    def test_bool(self):
        element = core.FunctionReturn(False)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "return false")

    def test_str(self):
        element = core.FunctionReturn("retval")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "return retval")

    def test_fn_call(self):
        C = cfile.CFactory()
        a_var = C.variable("a", "int")
        b_var = C.variable("b", "int")
        subtract = C.function("subtract", "int", params=[a_var, b_var])
        stmt = C.statement(C.fn_return(C.fn_call(subtract, [a_var, b_var])))
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual("return subtract(a, b);", writer.write_str_elem(stmt))


class TestTypedef(unittest.TestCase):

    def test_type_is_int(self):
        datatype = core.TypeDef("MyInt", "int")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int MyInt")

    def test_type_is_const_int(self):
        datatype = core.TypeDef("MyConstInt", "int", const=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef const int MyConstInt")

    def test_type_is_int_ptr(self):
        datatype = core.TypeDef("MyIntPtr", "int", pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int* MyIntPtr")

    def test_type_is_int_ptr__right_align(self):
        datatype = core.TypeDef("MyIntPtr", "int", pointer=True)
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int *MyIntPtr")

    def test_type_is_int__typedf_is_ptr(self):
        datatype = core.TypeDef("MyIntPtr", core.Type("int"), pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int* MyIntPtr")

    def test_type_is_int_ptr__typedef_is_ptr_left_align(self):
        datatype = core.TypeDef("MyIntPtrPtr", core.Type("int", pointer=True), pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int** MyIntPtrPtr")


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


class TestStructDeclaration(unittest.TestCase):

    def test_zero_sized_struct(self):
        struct = core.Struct("MyStruct")
        writer = cfile.Writer(cfile.StyleOptions())
        expected = """struct MyStruct
{
}"""
        self.assertEqual(expected, writer.write_str_elem(core.Declaration(struct)))

    def test_struct_with_int_member(self):
        struct = core.Struct("MyStruct", members=core.StructMember("first", "int"))
        writer = cfile.Writer(cfile.StyleOptions())
        expected = """struct MyStruct
{
    int first;
}"""
        self.assertEqual(expected, writer.write_str_elem(core.Declaration(struct)))

    def test_typedef_struct_statement(self):
        struct = core.Struct("Struct_IntPair",
                             members=[core.StructMember("first", "int"),
                                      core.StructMember("second", "int")])
        statement = core.Statement(core.Declaration(core.TypeDef("IntPair_T", core.Declaration(struct))))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(statement)
        expected = """typedef struct Struct_IntPair
{
    int first;
    int second;
} IntPair_T;"""
        self.assertEqual(expected, output)

    def test_struct_declaration_with_struct_ref_member(self):
        struct = core.Struct("os_alarm_cfg_tag",
                             members=[core.StructMember("taskPtr", core.Struct("os_task_tag"), pointer=True),
                                      core.StructMember("eventMask", "uint32_t"),
                                      core.StructMember("initDelayMs", "uint32_t"),
                                      core.StructMember("periodMs", "uint32_t")])
        statement = core.Statement(core.Declaration(core.TypeDef("os_alarm_cfg_t", core.Declaration(struct))))
        writer = cfile.Writer(cfile.StyleOptions())
        expected = """typedef struct os_alarm_cfg_tag
{
    struct os_task_tag* taskPtr;
    uint32_t eventMask;
    uint32_t initDelayMs;
    uint32_t periodMs;
} os_alarm_cfg_t;"""
        self.assertEqual(expected, writer.write_str_elem(statement))


class TestStructReference(unittest.TestCase):

    def test_struct_variable(self):
        struct = core.Variable("time", core.Struct("timespec"))
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual('struct timespec time', writer.write_str_elem(core.Declaration(struct)))

    def test_struct_parameter(self):
        func = core.Function("process_time", "void", params=[core.Variable("time",
                                                             core.Struct("timespec"))])
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual('void process_time(struct timespec time)', writer.write_str_elem(core.Declaration(func)))

    def test_struct_return_and_struct_parameter(self):
        func = core.Function("timespec_add",
                             core.Struct("timespec"),
                             static=True,
                             params=[core.Variable("time1", core.Struct("timespec")),
                                     core.Variable("time2", core.Struct("timespec"))])
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(func))
        self.assertEqual('static struct timespec timespec_add(struct timespec time1, struct timespec time2)', output)

    def test_struct_forward_declaration(self):
        """
        Forward declaration of struct as a separate statement
        """
        struct = core.Statement(core.Struct("os_task_tag"))
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual('struct os_task_tag;', writer.write_str_elem(struct))


class TestIfStatement(unittest.TestCase):

    def test_single_if_with_statement(self):
        C = cfile.CFactory()
        if_stmt = C.if_statement("a > 0", C.statement("a = 0"))
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual("if (a > 0) a = 0;", writer.write_str_elem(if_stmt))

    def test_if_else_if_else_with_statements(self):
        C = cfile.CFactory()
        if_stmt = (
            C.if_statement("x == 1", C.statement("y = 10"))
            .else_if("x == 2", C.statement("y = 20"))
            .else_branch(C.statement("y = 30"))
        )
        writer = cfile.Writer(cfile.StyleOptions())
        expected = "\n".join([
            "if (x == 1) y = 10;",
            "else if (x == 2) y = 20;",
            "else y = 30;",
        ])
        self.assertEqual(expected, writer.write_str_elem(if_stmt))

    def test_if_else_if_else_using_append(self):
        C = cfile.CFactory()
        if_stmt = C.if_statement()
        if_stmt.append("x == 1", C.statement("y = 10"))
        if_stmt.append("x == 2", C.statement("y = 20"))
        if_stmt.append(None, C.statement("y = 30"))
        writer = cfile.Writer(cfile.StyleOptions())
        expected = "\n".join([
            "if (x == 1) y = 10;",
            "else if (x == 2) y = 20;",
            "else y = 30;",
        ])
        self.assertEqual(expected, writer.write_str_elem(if_stmt))

    def test_if_else_if_else_with_sequence_allman(self):
        C = cfile.CFactory()
        if_stmt = (
            C.if_statement("a > 0", C.sequence(C.statement("a = 1")))
            .else_if("b > 0", C.sequence([C.statement("b = 1"), C.statement("a = 2")]))
            .else_branch(C.sequence(C.statement("a = 0")))
        )
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ALLMAN))
        expected = "\n".join([
            "if (a > 0)",
            "{",
            "    a = 1;",
            "}",
            "else if (b > 0)",
            "{",
            "    b = 1;",
            "    a = 2;",
            "}",
            "else",
            "{",
            "    a = 0;",
            "}",
        ])
        self.assertEqual(expected, writer.write_str_elem(if_stmt))

    def test_if_else_if_else_with_sequence_attach(self):
        C = cfile.CFactory()
        if_stmt = (
            C.if_statement("a > 0", C.sequence(C.statement("a = 1")))
            .else_if("b > 0", C.sequence(C.statement("b = 1")))
            .else_branch(C.sequence(C.statement("a = 0")))
        )
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "if (a > 0) {",
            "    a = 1;",
            "} else if (b > 0) {",
            "    b = 1;",
            "} else {",
            "    a = 0;",
            "}",
        ])
        self.assertEqual(expected, writer.write_str_elem(if_stmt))

    def test_if_inside_function_body(self):
        C = cfile.CFactory()
        code = C.sequence()
        code.append(C.declaration(C.function("check", "int", params=[C.variable("x", "int")])))
        body = C.sequence()
        body.append(
            C.if_statement("x > 0", C.sequence(C.statement(C.fn_return(1))))
            .else_branch(C.sequence(C.statement(C.fn_return(0))))
        )
        code.append(body)
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "int check(int x) {",
            "    if (x > 0) {",
            "        return 1;",
            "    } else {",
            "        return 0;",
            "    }",
            "}",
        ])
        self.assertEqual(expected, writer.write_str(code))

    def test_complex_condition_with_sequence(self):
        C = cfile.CFactory()
        j_var = C.variable("j", "int")
        init_stmt = C.statement(C.declaration(j_var, C.fn_call("call_some_function", ["x", "y"])))
        cond = C.sequence([init_stmt, "j > 0 && j < 24"])
        if_stmt = C.if_statement(cond, C.sequence(C.statement(C.fn_return(j_var))))
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "if (int j = call_some_function(x, y); j > 0 && j < 24) {",
            "    return j;",
            "}",
        ])
        self.assertEqual(expected, writer.write_str_elem(if_stmt))

    def test_cannot_append_after_else_branch(self):
        C = cfile.CFactory()
        if_stmt = C.if_statement("a > 0", C.statement("a = 1")).else_branch(C.statement("a = 0"))
        with self.assertRaises(RuntimeError):
            if_stmt.append("b > 0", C.statement("b = 1"))
        with self.assertRaises(RuntimeError):
            if_stmt.else_branch(C.statement("b = 0"))

    def test_first_branch_must_have_condition(self):
        C = cfile.CFactory()
        if_stmt = C.if_statement()
        with self.assertRaises(ValueError):
            if_stmt.append(None, C.statement("a = 0"))


class TestFlowControlAndSwitch(unittest.TestCase):

    def test_break_continue_goto_and_named_label(self):
        C = cfile.CFactory()
        writer = cfile.Writer(cfile.StyleOptions())
        cleanup = C.named_label("CLEANUP")
        self.assertEqual("break;", writer.write_str_elem(C.break_statement()))
        self.assertEqual("continue;", writer.write_str_elem(C.continue_statement()))
        self.assertEqual("goto CLEANUP;", writer.write_str_elem(C.goto_statement("CLEANUP")))
        self.assertEqual("goto CLEANUP;", writer.write_str_elem(C.goto_statement(cleanup)))
        self.assertEqual("CLEANUP:", writer.write_str_elem(cleanup))

    def test_void_return(self):
        C = cfile.CFactory()
        writer = cfile.Writer(cfile.StyleOptions())
        self.assertEqual("return;", writer.write_str_elem(C.statement(C.fn_return())))
        self.assertEqual("return;", writer.write_str_elem(C.return_statement()))
        self.assertEqual("return 0;", writer.write_str_elem(C.return_statement(0)))

    def test_switch_allman_default_case_indent(self):
        C = cfile.CFactory()
        code = C.sequence()
        switch_var = C.variable("value", "int")
        switch_body = C.sequence([
            C.switch_label(1),
            C.break_statement(),
            C.switch_label(2),
            C.break_statement(),
            C.switch_default(),
            C.goto_statement("CLEANUP"),
        ])
        code.append(C.switch(switch_var, switch_body))
        code.append(C.continue_statement())
        code.append(C.named_label("CLEANUP"))
        writer = cfile.Writer(cfile.StyleOptions())
        expected = "\n".join([
            "switch (value)",
            "{",
            "case 1:",
            "    break;",
            "case 2:",
            "    break;",
            "default:",
            "    goto CLEANUP;",
            "}",
            "continue;",
            "CLEANUP:",
        ])
        self.assertEqual(expected, writer.write_str(code))

    def test_switch_attach_with_indented_case_labels(self):
        C = cfile.CFactory()
        switch_var = C.variable("mode", "int")
        switch_body = C.sequence([
            C.switch_label("MODE_A"),
            C.statement("x = 1"),
            C.break_statement(),
            C.switch_default(),
            C.statement("x = 0"),
            C.break_statement(),
        ])
        stmt = C.switch(switch_var, switch_body)
        opts = cfile.StyleOptions(
            break_before_braces=style.BreakBeforeBraces.ATTACH,
            indent_case_labels=True,
        )
        writer = cfile.Writer(opts)
        expected = "\n".join([
            "switch (mode) {",
            "    case MODE_A:",
            "        x = 1;",
            "        break;",
            "    default:",
            "        x = 0;",
            "        break;",
            "}",
        ])
        self.assertEqual(expected, writer.write_str_elem(stmt))

    def test_switch_case_blocks_styles(self):
        C = cfile.CFactory()
        switch_var = C.variable("x", "int")
        case_block = C.sequence([
            C.statement(C.declaration(C.variable("tmp", "int"), 1)),
            C.break_statement(),
        ])
        stmt = C.switch(switch_var, C.sequence([C.switch_label(1), case_block]))

        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_attach = "\n".join([
            "switch (x) {",
            "case 1: {",
            "    int tmp = 1;",
            "    break;",
            "}",
            "}",
        ])
        self.assertEqual(expected_attach, attach_writer.write_str_elem(stmt))

        indented_block_writer = cfile.Writer(
            cfile.StyleOptions(
                break_before_braces=style.BreakBeforeBraces.ALLMAN,
                indent_case_blocks=True,
            )
        )
        expected_indented = "\n".join([
            "switch (x)",
            "{",
            "case 1:",
            "    {",
            "        int tmp = 1;",
            "        break;",
            "    }",
            "}",
        ])
        self.assertEqual(expected_indented, indented_block_writer.write_str_elem(stmt))

    def test_goto_label_indentation_inside_function(self):
        C = cfile.CFactory()
        cleanup = C.named_label("CLEANUP")
        body = C.sequence([
            C.if_statement("err", C.sequence([C.goto_statement(cleanup), C.named_label("INNER")])),
            cleanup,
            C.statement(C.fn_return(0)),
        ])
        writer_indented = cfile.Writer(cfile.StyleOptions(indent_goto_labels=True))
        expected_indented = "\n".join([
            "{",
            "    if (err)",
            "    {",
            "        goto CLEANUP;",
            "    INNER:",
            "    }",
            "CLEANUP:",
            "    return 0;",
            "}",
        ])
        self.assertEqual(expected_indented, writer_indented.write_str_elem(body))

        writer_unindented = cfile.Writer(cfile.StyleOptions(indent_goto_labels=False))
        expected_unindented = "\n".join([
            "{",
            "    if (err)",
            "    {",
            "        goto CLEANUP;",
            "INNER:",
            "    }",
            "CLEANUP:",
            "    return 0;",
            "}",
        ])
        self.assertEqual(expected_unindented, writer_unindented.write_str_elem(body))


class TestUnionAndNestedStructInitializers(unittest.TestCase):

    def test_union_declaration_and_reference(self):
        C = cfile.CFactory()
        u = C.union("data_u", members=[
            C.union_member("i", "int"),
            C.union_member("f", "float"),
        ])
        writer = cfile.Writer()
        expected_decl = "\n".join([
            "union data_u",
            "{",
            "    int i;",
            "    float f;",
            "};",
        ])
        self.assertEqual("union data_u;", writer.write_str_elem(C.statement(u)))
        self.assertEqual(expected_decl, writer.write_str_elem(C.statement(C.declaration(u))))
        var_stmt = C.statement(C.declaration(C.variable("val", u), {"i": 42}))
        self.assertEqual("union data_u val = {.i=42};", writer.write_str_elem(var_stmt))

    def test_anonymous_union_variable_declaration(self):
        C = cfile.CFactory()
        anon_union = C.union(members=[
            C.union_member("x", "int"),
            C.union_member("c", "char", array=4),
        ])
        u_var = C.variable("u", C.declaration(anon_union))
        stmt = C.statement(C.declaration(u_var, [1]))
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "union {",
            "    int x;",
            "    char c[4];",
            "} u = {1};",
        ])
        self.assertEqual(expected, writer.write_str_elem(stmt))

    def test_nested_struct_and_union_with_nested_and_designated_initializers(self):
        C = cfile.CFactory()
        addr_struct = C.struct("addr_t", members=[C.struct_member("port", "uint32_t")])
        in_union = C.union(members=[
            C.union_member("a8", "uint8_t", array=4),
            C.union_member("a16", "uint16_t", array=2),
        ])
        example = C.struct("example", members=[
            C.struct_member("addr", C.declaration(addr_struct)),
            C.struct_member("in_u", C.declaration(in_union)),
        ])
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_struct = "\n".join([
            "struct example {",
            "    struct addr_t {",
            "        uint32_t port;",
            "    } addr;",
            "    union {",
            "        uint8_t a8[4];",
            "        uint16_t a16[2];",
            "    } in_u;",
            "};",
        ])
        self.assertEqual(expected_struct, writer.write_str_elem(C.statement(C.declaration(example))))

        ex_pos = C.statement(C.declaration(C.variable("ex", example), [[80], [[127, 0, 0, 1]]]))
        self.assertEqual("struct example ex = {{80}, {{127, 0, 0, 1}}};", writer.write_str_elem(ex_pos))

        ex_named = C.statement(
            C.declaration(
                C.variable("ex", example),
                {"addr": {"port": 80}, "in_u": {"a8": [127, 0, 0, 1]}},
            )
        )
        self.assertEqual(
            "struct example ex = {.addr={.port=80}, .in_u={.a8={127, 0, 0, 1}}};",
            writer.write_str_elem(ex_named),
        )


class TestEnum(unittest.TestCase):

    def test_enum_declaration_with_prefix_and_member_references(self):
        C = cfile.CFactory()
        color_enum = C.enum("color", prefix="COLOR_")
        red = color_enum.make_member("RED", 0)
        green = color_enum.make_member("GREEN")
        blue = color_enum.make_member("BLUE", 10)

        writer = cfile.Writer()
        expected = "\n".join([
            "enum color",
            "{",
            "    COLOR_RED = 0,",
            "    COLOR_GREEN,",
            "    COLOR_BLUE = 10",
            "};",
        ])
        self.assertEqual(expected, writer.write_str_elem(C.statement(C.declaration(color_enum))))
        self.assertEqual("COLOR_RED", str(red))
        self.assertEqual("case COLOR_GREEN:", writer.write_str_elem(C.switch_label(green)))
        var_stmt = C.statement(C.declaration(C.variable("c", color_enum), blue))
        self.assertEqual("enum color c = COLOR_BLUE;", writer.write_str_elem(var_stmt))

    def test_enum_from_dict_and_list_and_typedef(self):
        C = cfile.CFactory()
        state_enum = C.enum(
            "state_tag",
            members={"IDLE": 0, "ACTIVE": 1, "ERROR": 255},
            prefix="STATE_",
        )
        state_t = C.typedef("state_t", C.declaration(state_enum))
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "typedef enum state_tag {",
            "    STATE_IDLE = 0,",
            "    STATE_ACTIVE = 1,",
            "    STATE_ERROR = 255",
            "} state_t;",
        ])
        self.assertEqual(expected, writer.write_str_elem(C.statement(C.declaration(state_t))))

        anon_enum = C.enum(members=["FIRST", ("SECOND", 2), C.enum_member("THIRD")], prefix="E_")
        expected_anon = "\n".join([
            "enum {",
            "    E_FIRST,",
            "    E_SECOND = 2,",
            "    E_THIRD",
            "};",
        ])
        self.assertEqual(expected_anon, writer.write_str_elem(C.statement(C.declaration(anon_enum))))


class TestLoops(unittest.TestCase):

    def test_while_loop_allman_and_attach(self):
        C = cfile.CFactory()
        count = C.variable("count", "int")
        body = C.sequence([
            C.statement(C.fn_call("process", count)),
            C.statement(f"{count}--"),
        ])
        loop = C.while_statement(f"{count} > 0", body)

        allman_writer = cfile.Writer()
        expected_allman = "\n".join([
            "while (count > 0)",
            "{",
            "    process(count);",
            "    count--;",
            "}",
        ])
        self.assertEqual(expected_allman, allman_writer.write_str_elem(loop))

        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_attach = "\n".join([
            "while (count > 0) {",
            "    process(count);",
            "    count--;",
            "}",
        ])
        self.assertEqual(expected_attach, attach_writer.write_str_elem(loop))

    def test_while_loop_single_statement_and_alias(self):
        C = cfile.CFactory()
        writer = cfile.Writer()
        loop = C.while_loop(True, C.statement(C.fn_call("poll")))
        self.assertEqual("while (true) poll();", writer.write_str_elem(loop))

    def test_do_while_allman_and_attach(self):
        C = cfile.CFactory()
        attempts = C.variable("attempts", "int")
        body = C.sequence([
            C.statement(f"{attempts}++"),
        ])
        loop = C.do_while_statement(body, f"{attempts} < 3")

        allman_writer = cfile.Writer()
        expected_allman = "\n".join([
            "do",
            "{",
            "    attempts++;",
            "}",
            "while (attempts < 3);",
        ])
        self.assertEqual(expected_allman, allman_writer.write_str_elem(loop))

        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected_attach = "\n".join([
            "do {",
            "    attempts++;",
            "} while (attempts < 3);",
        ])
        self.assertEqual(expected_attach, attach_writer.write_str_elem(loop))

        macro_loop = C.do_while(C.sequence(C.statement(C.fn_call("action"))), 0)
        expected_macro = "\n".join([
            "do {",
            "    action();",
            "} while (0);",
        ])
        self.assertEqual(expected_macro, attach_writer.write_str_elem(macro_loop))

    def test_for_statement_c99_declaration_and_variants(self):
        C = cfile.CFactory()
        i = C.variable("i", "int")
        n = C.variable("n", "int")
        body = C.sequence(C.statement(C.fn_call("work", i)))

        loop = C.for_statement(C.declaration(i, 0), f"{i} < {n}", f"{i}++", body)
        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        expected = "\n".join([
            "for (int i = 0; i < n; i++) {",
            "    work(i);",
            "}",
        ])
        self.assertEqual(expected, attach_writer.write_str_elem(loop))

        loop_from_stmt = C.for_loop(C.declaration_statement(i, 0), f"{i} < {n}", f"{i}++", body)
        self.assertEqual(expected, attach_writer.write_str_elem(loop_from_stmt))

        forever = C.for_statement(body=C.sequence(C.break_statement()))
        expected_forever = "\n".join([
            "for (;;) {",
            "    break;",
            "}",
        ])
        self.assertEqual(expected_forever, attach_writer.write_str_elem(forever))

        no_init = C.for_statement(condition=f"{i} < 10", update=f"{i}++", body=C.statement(C.fn_call("step", i)))
        self.assertEqual("for (; i < 10; i++) step(i);", attach_writer.write_str_elem(no_init))

    def test_multi_declaration_and_multi_statement_in_sequence_and_for_loop(self):
        C = cfile.CFactory()
        i = C.variable("i", "int")
        j = C.variable("j", "int")
        k = C.variable("k", "int", pointer=True)
        writer = cfile.Writer()

        decl_stmt = C.multi_declaration_statement((i, 0), (j, 0), (k, "NULL"))
        self.assertEqual("int i = 0, j = 0, *k = NULL;", writer.write_str_elem(decl_stmt))

        mixed_decl = C.multi_declaration_statement(i, C.declaration(j, 1), (k, "NULL"))
        self.assertEqual("int i, j = 1, *k = NULL;", writer.write_str_elem(mixed_decl))

        multi_stmt = C.multi_statement(C.assignment(i, 2), C.assignment(j, 3))
        self.assertEqual("i = 2, j = 3;", writer.write_str_elem(multi_stmt))

        attach_writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        for_with_multi_stmt = C.for_loop(
            C.multi_statement(C.assignment(i, 0), C.assignment(j, 0)),
            f"{i} < 10",
            C.multi_statement(f"{i}++", f"{j}--"),
            C.sequence(C.statement(C.fn_call("use", [i, j]))),
        )
        expected_for_stmt = "\n".join([
            "for (i = 0, j = 0; i < 10; i++, j--) {",
            "    use(i, j);",
            "}",
        ])
        self.assertEqual(expected_for_stmt, attach_writer.write_str_elem(for_with_multi_stmt))

        for_with_multi_decl = C.for_loop(
            C.multi_declaration((i, 0), (j, 0)),
            f"{i} < 10",
            f"{i}++",
            C.sequence(C.statement(C.fn_call("use", [i, j]))),
        )
        expected_for_decl = "\n".join([
            "for (int i = 0, j = 0; i < 10; i++) {",
            "    use(i, j);",
            "}",
        ])
        self.assertEqual(expected_for_decl, attach_writer.write_str_elem(for_with_multi_decl))

    def test_multi_declaration_incompatible_types_raises(self):
        C = cfile.CFactory()
        i = C.variable("i", "int")
        f = C.variable("f", "float")
        s = C.variable("s", "int", static=True)
        with self.assertRaises(ValueError):
            C.multi_declaration(i, f)
        with self.assertRaises(ValueError):
            C.multi_declaration(i, s)


class TestQualifiersAndBugFixes(unittest.TestCase):

    def test_volatile_on_typedef_non_pointer_and_pointer(self):
        C = cfile.CFactory()
        td_val = C.typedef("V_T", "uint8", volatile=True)
        td_cv_val = C.typedef("CV_T", "uint8", const=True, volatile=True)
        td_ptr = C.typedef(
            "P_T",
            C.type("uint8", const=True, volatile=True),
            pointer=True,
            const=True,
            volatile=True,
        )

        left_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        self.assertEqual("typedef volatile uint8 V_T;", left_writer.write_str(C.declaration_statement(td_val)))
        self.assertEqual(
            "typedef const volatile uint8 CV_T;",
            left_writer.write_str(C.declaration_statement(td_cv_val)),
        )
        self.assertEqual(
            "typedef const volatile uint8* const volatile P_T;",
            left_writer.write_str(C.declaration_statement(td_ptr)),
        )
        self.assertEqual(
            "typedef const volatile uint8 *const volatile P_T;",
            right_writer.write_str(C.declaration_statement(td_ptr)),
        )
        self.assertEqual(
            "typedef const volatile uint8 * const volatile P_T;",
            mid_writer.write_str(C.declaration_statement(td_ptr)),
        )

    def test_const_and_volatile_on_non_pointer_variable_struct_union_and_param(self):
        C = cfile.CFactory()
        writer = cfile.Writer()

        x = C.variable("x", "uint8", const=True)
        y = C.variable("y", "uint8", volatile=True)
        z = C.variable("z", "uint8", const=True, volatile=True)
        no_dup = C.variable("nd", C.type("uint8", const=True, volatile=True), const=True, volatile=True)
        self.assertEqual("const uint8 x;", writer.write_str(C.declaration_statement(x)))
        self.assertEqual("volatile uint8 y;", writer.write_str(C.declaration_statement(y)))
        self.assertEqual("const volatile uint8 z;", writer.write_str(C.declaration_statement(z)))
        self.assertEqual("const volatile uint8 nd;", writer.write_str(C.declaration_statement(no_dup)))

        fn = C.function("rte_run", "void", params=[C.variable("self", "Rte_Instance", const=True)])
        self.assertEqual("void rte_run(const Rte_Instance self);", writer.write_str(C.declaration_statement(fn)))

        s = C.struct("regs_t", members=[
            C.struct_member("status", "uint32", volatile=True),
            C.struct_member("config", "uint32", const=True),
            C.struct_member("reg_ptr", "uint32", pointer=True, const=True, volatile=True),
        ])
        expected_struct = "\n".join([
            "struct regs_t",
            "{",
            "    volatile uint32 status;",
            "    const uint32 config;",
            "    uint32* const volatile reg_ptr;",
            "};",
        ])
        self.assertEqual(expected_struct, writer.write_str(C.declaration_statement(s)))

        u = C.union("raw_u", members=[
            C.union_member("b", "uint8", const=True, volatile=True),
        ])
        expected_union = "\n".join([
            "union raw_u",
            "{",
            "    const volatile uint8 b;",
            "};",
        ])
        self.assertEqual(expected_union, writer.write_str(C.declaration_statement(u)))

    def test_pointer_qualifiers_on_variable_all_alignments(self):
        C = cfile.CFactory()
        p = C.variable("p", "uint8", pointer=True, const=True, volatile=True)
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        self.assertEqual("uint8* const volatile p;", left_w.write_str(C.declaration_statement(p)))
        self.assertEqual("uint8 *const volatile p;", right_w.write_str(C.declaration_statement(p)))
        self.assertEqual("uint8 * const volatile p;", mid_w.write_str(C.declaration_statement(p)))


class TestArraysAndMultiLevelPointers(unittest.TestCase):

    def test_multi_dimensional_unsized_and_symbolic_arrays(self):
        C = cfile.CFactory()
        writer = cfile.Writer()

        td_2d = C.typedef("ArrArrD", "uint8", array=[15, 10])
        self.assertEqual("typedef uint8 ArrArrD[15][10];", writer.write_str(C.declaration_statement(td_2d)))

        v_sym = C.variable("name", "char", array="MAX_LEN")
        v_empty_str = C.variable("table1", "uint8", const=True, extern=True, array="")
        v_empty_list = C.variable("table2", "uint8", const=True, extern=True, array=[])
        v_none_list = C.variable("table3", "uint8", array=[None])
        v_partial = C.variable("rows", "int", array=[None, 4])
        v_sym_2d = C.variable("grid", "uint8", array=["ROWS", "COLS"])

        self.assertEqual("char name[MAX_LEN];", writer.write_str(C.declaration_statement(v_sym)))
        self.assertEqual("extern const uint8 table1[];", writer.write_str(C.declaration_statement(v_empty_str)))
        self.assertEqual("extern const uint8 table2[];", writer.write_str(C.declaration_statement(v_empty_list)))
        self.assertEqual("uint8 table3[];", writer.write_str(C.declaration_statement(v_none_list)))
        self.assertEqual("int rows[][4];", writer.write_str(C.declaration_statement(v_partial)))
        self.assertEqual("uint8 grid[ROWS][COLS];", writer.write_str(C.declaration_statement(v_sym_2d)))

        pkt = C.struct("packet_t", members=[
            C.struct_member("matrix", "uint8", array=(4, 8)),
            C.struct_member("payload", "uint8", array=[]),
        ])
        expected_pkt = "\n".join([
            "struct packet_t",
            "{",
            "    uint8 matrix[4][8];",
            "    uint8 payload[];",
            "};",
        ])
        self.assertEqual(expected_pkt, writer.write_str(C.declaration_statement(pkt)))

        with self.assertRaises(TypeError):
            C.variable("bad", "int", array=True)  # type: ignore[arg-type]

    def test_multi_level_pointers(self):
        C = cfile.CFactory()
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        v_pp = C.variable("buf", C.type("uint8", const=True), pointer=2)
        self.assertEqual("const uint8** buf;", left_w.write_str(C.declaration_statement(v_pp)))
        self.assertEqual("const uint8 **buf;", right_w.write_str(C.declaration_statement(v_pp)))
        self.assertEqual("const uint8 ** buf;", mid_w.write_str(C.declaration_statement(v_pp)))

        v_nested_var = C.variable("pp", C.type("uint8", const=True, pointer=True), pointer=True)
        self.assertEqual("const uint8** pp;", left_w.write_str(C.declaration_statement(v_nested_var)))
        self.assertEqual("const uint8 **pp;", right_w.write_str(C.declaration_statement(v_nested_var)))

        t_const_ptr_ptr = C.type(C.type("uint8", const=True, pointer=True), const=True, pointer=True)
        self.assertEqual("const uint8* const*", left_w.write_str(C.declaration(t_const_ptr_ptr)))
        self.assertEqual("const uint8 *const *", right_w.write_str(C.declaration(t_const_ptr_ptr)))
        self.assertEqual("const uint8 * const *", mid_w.write_str(C.declaration(t_const_ptr_ptr)))

        v_const_ptr_ptr = C.variable("p", t_const_ptr_ptr)
        self.assertEqual("const uint8* const* p;", left_w.write_str(C.declaration_statement(v_const_ptr_ptr)))
        self.assertEqual("const uint8 *const *p;", right_w.write_str(C.declaration_statement(v_const_ptr_ptr)))

        with self.assertRaises(ValueError):
            C.variable("bad", "int", pointer=-1)


class TestFunctionPointersInlineVariadicAndBitFields(unittest.TestCase):

    def test_function_pointers_in_all_contexts(self):
        C = cfile.CFactory()
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))

        read_fp_type = C.function_pointer(
            return_type="Std_ReturnType",
            params=[C.variable("data", "uint8", pointer=True)],
        )
        td = C.typedef("Rte_Read_Fn", read_fp_type)
        self.assertEqual(
            "typedef Std_ReturnType (*Rte_Read_Fn)(uint8* data);",
            left_w.write_str(C.declaration_statement(td)),
        )
        self.assertEqual(
            "typedef Std_ReturnType (*Rte_Read_Fn)(uint8 *data);",
            right_w.write_str(C.declaration_statement(td)),
        )

        # Variable, const function pointer, array of function pointers
        handler = C.function_pointer("handler", "void", params=[C.variable("ctx", "void", pointer=True)])
        self.assertEqual("void (*handler)(void* ctx);", left_w.write_str(C.declaration_statement(handler)))

        const_handler = C.function_pointer("handler", "void", const=True)
        self.assertEqual("void (* const handler)(void);", left_w.write_str(C.declaration_statement(const_handler)))
        self.assertEqual("void (*const handler)(void);", right_w.write_str(C.declaration_statement(const_handler)))

        table_var = C.variable("handlers", C.function_pointer(return_type="void"), array=4)
        self.assertEqual("void (*handlers[4])(void);", left_w.write_str(C.declaration_statement(table_var)))

        # Pointer return type
        ret_ptr_fp = C.function_pointer("alloc", C.type("uint8", pointer=True), params=[C.variable("sz", "size_t")])
        self.assertEqual("uint8* (*alloc)(size_t sz);", left_w.write_str(C.declaration_statement(ret_ptr_fp)))
        self.assertEqual("uint8 *(*alloc)(size_t sz);", right_w.write_str(C.declaration_statement(ret_ptr_fp)))

        # Struct members (both via struct_member and direct FunctionPointer)
        cds = C.struct("Rte_CDS_Swc", members=[
            C.struct_member(
                "Read_Speed",
                C.function_pointer(return_type="Std_ReturnType", params=[C.variable("data", "uint16", pointer=True)]),
            ),
            C.function_pointer("Write_Cmd", "Std_ReturnType", params=[C.variable("cmd", "uint8")]),
        ])
        expected_cds = "\n".join([
            "struct Rte_CDS_Swc",
            "{",
            "    Std_ReturnType (*Read_Speed)(uint16* data);",
            "    Std_ReturnType (*Write_Cmd)(uint8 cmd);",
            "};",
        ])
        self.assertEqual(expected_cds, left_w.write_str(C.declaration_statement(cds)))

        # Function parameter
        reg_fn = C.function("register_cb", "void", params=[handler])
        self.assertEqual(
            "void register_cb(void (*handler)(void* ctx));",
            left_w.write_str(C.declaration_statement(reg_fn)),
        )

    def test_inline_and_variadic_functions(self):
        C = cfile.CFactory()
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))

        read_u16 = C.function(
            "read_u16",
            "uint16",
            static=True,
            inline=True,
            params=[C.variable("buf", C.type("uint8", const=True), pointer=True)],
        )
        body = C.sequence(C.return_statement("((uint16)buf[0] << 8U) | buf[1]"))
        expected_inline = "\n".join([
            "static inline uint16 read_u16(const uint8* buf) {",
            "    return ((uint16)buf[0] << 8U) | buf[1];",
            "}",
        ])
        self.assertEqual(expected_inline, writer.write_str(C.declaration(read_u16, body)))

        log_fn = C.function(
            "log_msg",
            "int",
            params=[C.variable("fmt", C.type("char", const=True), pointer=True)],
            variadic=True,
        )
        self.assertEqual("int log_msg(const char* fmt, ...);", writer.write_str(C.declaration_statement(log_fn)))
        self.assertEqual('log_msg("x=%d", 42)', writer.write_str(C.fn_call(log_fn, [C.str_literal("x=%d"), 42])))
        with self.assertRaises(ValueError):
            C.fn_call(log_fn)

        c23_var = C.function("any_args", "void", variadic=True)
        self.assertEqual("void any_args(...);", writer.write_str(C.declaration_statement(c23_var)))

    def test_struct_and_union_bit_fields(self):
        C = cfile.CFactory()
        writer = cfile.Writer(cfile.StyleOptions(break_before_braces=style.BreakBeforeBraces.ATTACH))
        flags = C.struct("flags_t", members=[
            C.struct_member("enabled", "uint32", bit_width=1),
            C.struct_member("priority", "uint32", bit_width=3),
            C.struct_member("reserved", "uint32", bit_width=28),
        ])
        expected = "\n".join([
            "struct flags_t {",
            "    uint32 enabled : 1;",
            "    uint32 priority : 3;",
            "    uint32 reserved : 28;",
            "};",
        ])
        self.assertEqual(expected, writer.write_str(C.declaration_statement(flags)))

        with self.assertRaises(ValueError):
            C.struct_member("bad_ptr", "uint32", pointer=True, bit_width=1)
        with self.assertRaises(ValueError):
            C.struct_member("bad_arr", "uint32", array=2, bit_width=1)
        with self.assertRaises(ValueError):
            C.struct_member("bad_neg", "uint32", bit_width=-1)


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


class TestEastConstAndDataTypeWrapping(unittest.TestCase):

    def _east_writer(self, pointer_alignment: style.Alignment = style.Alignment.RIGHT) -> cfile.Writer:
        return cfile.Writer(
            cfile.StyleOptions(
                indent_width=2,
                pointer_alignment=pointer_alignment,
                type_qualifier_order=["type", "const", "volatile"],
            )
        )

    def test_east_const_on_pointer_and_non_pointer_declarations(self) -> None:
        C = cfile.CFactory()
        right_w = self._east_writer(style.Alignment.RIGHT)
        left_w = self._east_writer(style.Alignment.LEFT)

        # Type with pointer=True must keep const on the pointed-to base type (before *)
        ptr_to_const = C.type("uint8_t", const=True, pointer=True)
        self.assertEqual("uint8_t const *", right_w.write_str(C.declaration(ptr_to_const)))
        self.assertEqual("uint8_t const*", left_w.write_str(C.declaration(ptr_to_const)))

        v_ptr = C.variable("buf", ptr_to_const)
        self.assertEqual("uint8_t const *buf;", right_w.write_str(C.declaration_statement(v_ptr)))
        self.assertEqual("uint8_t const* buf;", left_w.write_str(C.declaration_statement(v_ptr)))

        # Const pointer to const uint8_t
        v_const_ptr = C.variable("p", C.type("uint8_t", const=True), pointer=True, const=True)
        self.assertEqual("uint8_t const *const p;", right_w.write_str(C.declaration_statement(v_const_ptr)))
        self.assertEqual("uint8_t const* const p;", left_w.write_str(C.declaration_statement(v_const_ptr)))

        # Non-pointer Variable, MultiDeclaration, TypeDef, StructMember, and Struct/TypeDef references
        rc_var = C.variable("rc", "apx_error_t", const=True)
        self.assertEqual("apx_error_t const rc;", right_w.write_str(C.declaration_statement(rc_var)))

        cv_var = C.variable("reg", C.type("uint32_t", volatile=True), const=True)
        self.assertEqual("uint32_t const volatile reg;", right_w.write_str(C.declaration_statement(cv_var)))

        a_var = C.variable("a", "int", const=True)
        b_var = C.variable("b", "int", const=True)
        self.assertEqual(
            "int const a = 1, b = 2;",
            right_w.write_str(C.multi_declaration_statement((a_var, 1), (b_var, 2))),
        )

        desc_td = C.typedef("apx_static_node_desc_t", "struct apx_static_node_desc_tag")
        desc_var = C.variable("m_node_desc", desc_td, static=True, const=True)
        self.assertEqual(
            "static apx_static_node_desc_t const m_node_desc;",
            right_w.write_str(C.declaration_statement(desc_var)),
        )

        st = C.struct("point_tag", [C.struct_member("x", "int", const=True)])
        self.assertEqual(
            "struct point_tag const pt;",
            right_w.write_str(C.declaration_statement(C.variable("pt", st, const=True))),
        )
        self.assertEqual(
            "\n".join(["struct point_tag", "{", "  int const x;", "};"]),
            right_w.write_str(C.declaration_statement(st)),
        )

        td_const = C.typedef("const_u16_t", "uint16_t", const=True)
        self.assertEqual("typedef uint16_t const const_u16_t;", right_w.write_str(C.declaration_statement(td_const)))

    def test_type_wrapping_typedef_struct_union_and_enum(self) -> None:
        C = cfile.CFactory()
        right_w = self._east_writer(style.Alignment.RIGHT)
        west_w = cfile.Writer()

        pos_td = C.typedef("VehiclePosition_t", "struct VehiclePosition_tag")
        st = C.struct("apx_node_instance_tag")
        un = C.union("raw_tag")
        en = C.enum("state_tag")

        param = C.variable("val", C.type(pos_td, const=True), pointer=True)
        fn = C.function("Write_Pos", "apx_error_t", params=[param])
        self.assertEqual(
            "apx_error_t Write_Pos(VehiclePosition_t const *val);",
            right_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "apx_error_t Write_Pos(const VehiclePosition_t* val);",
            west_w.write_str(C.declaration_statement(fn)),
        )

        get_fn = C.function("GetNode", C.type(st, const=True, pointer=True))
        self.assertEqual(
            "struct apx_node_instance_tag const *GetNode(void);",
            right_w.write_str(C.declaration_statement(get_fn)),
        )
        self.assertEqual(
            "union raw_tag const *u;",
            right_w.write_str(C.declaration_statement(C.variable("u", C.type(un, const=True, pointer=True)))),
        )
        self.assertEqual(
            "enum state_tag const *e;",
            right_w.write_str(C.declaration_statement(C.variable("e", C.type(en, const=True, pointer=True)))),
        )

        # MultiDeclaration compatibility with wrapped TypeDef
        p1 = C.variable("p1", C.type(pos_td, const=True), pointer=True)
        p2 = C.variable("p2", C.type(pos_td, const=True), pointer=True)
        self.assertEqual(
            "VehiclePosition_t const *p1, *p2;",
            right_w.write_str(C.multi_declaration_statement(p1, p2)),
        )

        fp = C.function_pointer("cb", "void")
        with self.assertRaises(TypeError):
            C.type(fp)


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


class TestRestrictAndAtomicQualifiers(unittest.TestCase):

    def test_restrict_on_pointers_and_parameters(self) -> None:
        C = cfile.CFactory()
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        # memcpy-style function prototype with restrict pointer parameters
        fn = C.function("my_memcpy", C.type("void", pointer=True))
        fn.make_param("dst", "void", pointer=True, restrict=True)
        fn.make_param("src", C.type("void", const=True), pointer=True, restrict=True)
        fn.make_param("n", "size_t")
        self.assertEqual(
            "void* my_memcpy(void* restrict dst, const void* restrict src, size_t n);",
            left_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "void *my_memcpy(void *restrict dst, const void *restrict src, size_t n);",
            right_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "void * my_memcpy(void * restrict dst, const void * restrict src, size_t n);",
            mid_w.write_str(C.declaration_statement(fn)),
        )

        # Combining const + restrict on pointer variable
        p_const_restrict = C.variable("p", "int", pointer=True, const=True, restrict=True)
        self.assertEqual("int* const restrict p;", left_w.write_str(C.declaration_statement(p_const_restrict)))
        self.assertEqual("int *const restrict p;", right_w.write_str(C.declaration_statement(p_const_restrict)))
        self.assertEqual("int * const restrict p;", mid_w.write_str(C.declaration_statement(p_const_restrict)))

        # restrict on Type itself (and variable using that Type)
        restrict_void_ptr = C.type("void", pointer=True, restrict=True)
        self.assertEqual("void* restrict", left_w.write_str(C.declaration(restrict_void_ptr)))
        self.assertEqual("void *restrict", right_w.write_str(C.declaration(restrict_void_ptr)))
        self.assertEqual("void * restrict", mid_w.write_str(C.declaration(restrict_void_ptr)))

        v_from_type = C.variable("buf", restrict_void_ptr)
        self.assertEqual("void* restrict buf;", left_w.write_str(C.declaration_statement(v_from_type)))
        self.assertEqual("void *restrict buf;", right_w.write_str(C.declaration_statement(v_from_type)))
        self.assertEqual("void * restrict buf;", mid_w.write_str(C.declaration_statement(v_from_type)))

        # restrict on Variable whose Type is already a pointer (and typedef pointer)
        v_ptr_type = C.variable("out", C.type("uint8_t", pointer=True), restrict=True)
        self.assertEqual("uint8_t* restrict out;", left_w.write_str(C.declaration_statement(v_ptr_type)))
        self.assertEqual("uint8_t *restrict out;", right_w.write_str(C.declaration_statement(v_ptr_type)))
        self.assertEqual("uint8_t * restrict out;", mid_w.write_str(C.declaration_statement(v_ptr_type)))

        byte_ptr_td = C.typedef("byte_ptr_t", "uint8_t", pointer=True)
        v_td_restrict = C.variable("ptr", byte_ptr_td, restrict=True)
        self.assertEqual("byte_ptr_t restrict ptr;", right_w.write_str(C.declaration_statement(v_td_restrict)))

        # typedef, struct member, and multi-declaration with restrict
        self.assertEqual(
            "typedef uint8_t *restrict rbuf_t;",
            right_w.write_str(C.typedef_statement("rbuf_t", "uint8_t", pointer=True, restrict=True)),
        )
        s = C.struct("span")
        s.make_member("data", "uint8_t", pointer=True, restrict=True)
        self.assertIn("uint8_t *restrict data;", right_w.write_str(C.declaration_statement(s)))

        a = C.variable("a", "int", pointer=True, restrict=True)
        b = C.variable("b", "int", pointer=True, restrict=True)
        self.assertEqual(
            "int *restrict a, *restrict b;",
            right_w.write_str(C.multi_declaration_statement(a, b)),
        )

        # Nested pointer Type with restrict
        nested_r = C.type(C.type("int", pointer=True, restrict=True), pointer=True)
        self.assertEqual("int* restrict*", left_w.write_str(C.declaration(nested_r)))
        self.assertEqual("int *restrict *", right_w.write_str(C.declaration(nested_r)))

        # restrict on non-pointer types must raise ValueError
        with self.assertRaises(ValueError):
            C.variable("bad", "int", restrict=True)
        with self.assertRaises(ValueError):
            C.type("int", restrict=True)
        with self.assertRaises(ValueError):
            C.struct_member("bad", "int", restrict=True)
        with self.assertRaises(ValueError):
            C.typedef("bad_t", "int", restrict=True)

    def test_atomic_qualifier_west_east_and_pointers(self) -> None:
        C = cfile.CFactory()
        west_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        east_w = cfile.Writer(
            cfile.StyleOptions(
                pointer_alignment=style.Alignment.RIGHT,
                type_qualifier_order=["type", "const", "volatile"],
            )
        )
        custom_east_w = cfile.Writer(
            cfile.StyleOptions(
                pointer_alignment=style.Alignment.RIGHT,
                type_qualifier_order=["type", "_Atomic", "const", "volatile"],
            )
        )

        cnt = C.variable("counter", "uint32_t", atomic=True)
        self.assertEqual("_Atomic uint32_t counter;", west_w.write_str(C.declaration_statement(cnt)))
        self.assertEqual("uint32_t _Atomic counter;", east_w.write_str(C.declaration_statement(cnt)))

        const_atomic = C.variable("flag", "bool", const=True, atomic=True)
        self.assertEqual("const _Atomic bool flag;", west_w.write_str(C.declaration_statement(const_atomic)))
        self.assertEqual("bool const _Atomic flag;", east_w.write_str(C.declaration_statement(const_atomic)))
        self.assertEqual("bool _Atomic const flag;", custom_east_w.write_str(C.declaration_statement(const_atomic)))

        # Atomic pointer vs pointer to atomic value
        atomic_ptr = C.variable("head", "node_t", pointer=True, atomic=True)
        ptr_to_atomic = C.variable("ref", C.type("uint32_t", atomic=True), pointer=True)
        self.assertEqual("node_t *_Atomic head;", west_w.write_str(C.declaration_statement(atomic_ptr)))
        self.assertEqual("_Atomic uint32_t *ref;", west_w.write_str(C.declaration_statement(ptr_to_atomic)))

        # Typedef and struct member with atomic
        self.assertEqual(
            "typedef _Atomic uint32_t atomic_u32_t;",
            west_w.write_str(C.typedef_statement("atomic_u32_t", "uint32_t", atomic=True)),
        )
        s = C.struct("state")
        s.make_member("seq", "uint32_t", atomic=True)
        self.assertIn("_Atomic uint32_t seq;", west_w.write_str(C.declaration_statement(s)))

        # MultiDeclaration rejects mismatched atomic base qualifier
        a1 = C.variable("a", "int", atomic=True)
        a2 = C.variable("b", "int")
        with self.assertRaises(ValueError):
            C.multi_declaration(a1, a2)

    def test_register_and_thread_local_storage_classes(self) -> None:
        C = cfile.CFactory()
        c99_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C99))
        c11_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C11))
        c23_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C23))

        # register variable, parameter, and multi-declaration
        reg_i = C.variable("i", "int", register=True)
        reg_j = C.variable("j", "int", register=True)
        self.assertEqual("register int i = 0;", c99_w.write_str(C.declaration_statement(reg_i, 0)))
        self.assertEqual(
            "register int i = 0, j = 1;",
            c99_w.write_str(C.multi_declaration_statement((reg_i, 0), (reg_j, 1))),
        )
        fn = C.function("hot_loop", "void")
        fn.make_param("count", "size_t", register=True)
        self.assertEqual("void hot_loop(register size_t count);", c99_w.write_str(C.declaration_statement(fn)))

        # thread_local adapts to CStd (< C23 -> _Thread_local, >= C23 -> thread_local)
        tls = C.variable("last_err", "int", thread_local=True)
        static_tls = C.variable("tls_buf", "uint8_t", static=True, array=16, thread_local=True)
        extern_tls = C.variable("shared_ctx", "ctx_t", pointer=True, extern=True, thread_local=True)

        self.assertEqual("_Thread_local int last_err = 0;", c99_w.write_str(C.declaration_statement(tls, 0)))
        self.assertEqual("_Thread_local int last_err = 0;", c11_w.write_str(C.declaration_statement(tls, 0)))
        self.assertEqual("thread_local int last_err = 0;", c23_w.write_str(C.declaration_statement(tls, 0)))

        self.assertEqual(
            "static _Thread_local uint8_t tls_buf[16];",
            c11_w.write_str(C.declaration_statement(static_tls)),
        )
        self.assertEqual(
            "static thread_local uint8_t tls_buf[16];",
            c23_w.write_str(C.declaration_statement(static_tls)),
        )
        self.assertEqual(
            "extern _Thread_local ctx_t* shared_ctx;",
            c11_w.write_str(C.declaration_statement(extern_tls)),
        )
        self.assertEqual(
            "extern thread_local ctx_t* shared_ctx;",
            c23_w.write_str(C.declaration_statement(extern_tls)),
        )

        # Invalid storage class combinations
        with self.assertRaises(ValueError):
            C.variable("bad1", "int", static=True, extern=True)
        with self.assertRaises(ValueError):
            C.variable("bad2", "int", static=True, register=True)
        with self.assertRaises(ValueError):
            C.variable("bad3", "int", extern=True, register=True)
        with self.assertRaises(ValueError):
            C.variable("bad4", "int", register=True, thread_local=True)
        with self.assertRaises(ValueError):
            C.multi_declaration(tls, C.variable("plain", "int"))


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
