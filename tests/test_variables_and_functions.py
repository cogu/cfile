"""Unit tests for variables, functions, calls, returns, and function pointers."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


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


if __name__ == '__main__':
    unittest.main()
