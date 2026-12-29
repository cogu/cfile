"""Unit tests for statements, sequences, blocks, branches, switches, and loops."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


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


class TestStaticAssert(unittest.TestCase):

    def test_static_assert_c11_and_c23_forms(self) -> None:
        C = cfile.CFactory()
        c11_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C11))
        c23_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C23))

        # With message
        sa_msg = C.static_assert("sizeof(uint32_t) == 4", "uint32_t must be 4 bytes")
        self.assertEqual(
            '_Static_assert(sizeof(uint32_t) == 4, "uint32_t must be 4 bytes");',
            c11_w.write_str(sa_msg),
        )
        self.assertEqual(
            'static_assert(sizeof(uint32_t) == 4, "uint32_t must be 4 bytes");',
            c23_w.write_str(sa_msg),
        )

        # Without message: C11 emits empty string for -Wpedantic compliance, C23 emits single-arg form
        sa_plain = C.static_assert("sizeof(char) == 1")
        self.assertEqual('_Static_assert(sizeof(char) == 1, "");', c11_w.write_str(sa_plain))
        self.assertEqual("static_assert(sizeof(char) == 1);", c23_w.write_str(sa_plain))

        # Escaped quotes in message and explicit StringLiteral
        sa_escaped = C.static_assert("ALIGN == 8", 'expected "8" bytes')
        self.assertEqual('_Static_assert(ALIGN == 8, "expected \\"8\\" bytes");', c11_w.write_str(sa_escaped))
        sa_lit = C.static_assert("OK", C.str_literal("already literal"))
        self.assertEqual('_Static_assert(OK, "already literal");', c11_w.write_str(sa_lit))

        # Element condition and trailing line comment inside a sequence
        seq = C.sequence([
            [C.static_assert(C.fn_call("IS_POW2", ["BUF_SIZE"]), "power of two"), C.line_comment("ring buffer")],
        ])
        self.assertEqual(
            '_Static_assert(IS_POW2(BUF_SIZE), "power of two"); // ring buffer',
            c11_w.write_str(seq),
        )

    def test_static_assert_inside_struct_union_and_validation(self) -> None:
        C = cfile.CFactory()
        c11_attach = cfile.Writer(
            cfile.StyleOptions(
                break_before_braces=style.BreakBeforeBraces.ATTACH,
                indent_width=2,
                standard=cfile.CStd.C11,
            )
        )
        c23_attach = cfile.Writer(
            cfile.StyleOptions(
                break_before_braces=style.BreakBeforeBraces.ATTACH,
                indent_width=2,
                standard=cfile.CStd.C23,
            )
        )

        pkt = C.struct("pkt", [
            C.struct_member("a", "uint8_t"),
            C.static_assert("sizeof(uint8_t) == 1", "byte size"),
        ])
        expected_struct = "\n".join([
            "struct pkt {",
            "  uint8_t a;",
            '  _Static_assert(sizeof(uint8_t) == 1, "byte size");',
            "};",
        ])
        self.assertEqual(expected_struct, c11_attach.write_str(C.declaration_statement(pkt)))

        u = C.union("raw_u")
        u.make_member("v", "uint32_t")
        u.append(C.static_assert("sizeof(uint32_t) == 4"))
        expected_union = "\n".join([
            "union raw_u {",
            "  uint32_t v;",
            "  static_assert(sizeof(uint32_t) == 4);",
            "};",
        ])
        self.assertEqual(expected_union, c23_attach.write_str(C.declaration_statement(u)))

        # Validation errors
        with self.assertRaises(ValueError):
            C.static_assert("")
        with self.assertRaises(TypeError):
            C.static_assert(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            C.static_assert("1", 42)  # type: ignore[arg-type]


if __name__ == '__main__':
    unittest.main()
