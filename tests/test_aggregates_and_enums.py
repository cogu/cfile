"""Unit tests for structs, unions, and enums."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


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


if __name__ == '__main__':
    unittest.main()
