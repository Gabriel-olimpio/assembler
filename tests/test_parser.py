import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from parser.parser import Parser


class ParserTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.source = Path(directory) / "Program.asm"

    def test_reads_instruction_types_and_fields(self):
        self.source.write_text(
            "// Comentário\n\n\t@21 // número\nD = M + 1\t; JGT\n"
            "0;JMP\nMD=D\nD\n( LOOP ) // rótulo\n@LOOP",
            encoding="utf-8",
        )
        parser = Parser(self.source)
        expected = [
            ("A_INSTRUCTION", "21"),
            ("C_INSTRUCTION", "D", "M+1", "JGT"),
            ("C_INSTRUCTION", "", "0", "JMP"),
            ("C_INSTRUCTION", "MD", "D", ""),
            ("C_INSTRUCTION", "", "D", ""),
            ("L_INSTRUCTION", "LOOP"),
            ("A_INSTRUCTION", "LOOP"),
        ]

        for instruction in expected:
            with self.subTest(instruction=instruction):
                self.assertTrue(parser.has_more_instructions())
                parser.advance()
                kind = parser.instruction_type()
                if kind == "C_INSTRUCTION":
                    actual = kind, parser.dest(), parser.comp(), parser.jump()
                else:
                    actual = kind, parser.symbol()
                self.assertEqual(actual, instruction)

        self.assertFalse(parser.has_more_instructions())

    def test_ignores_empty_and_comment_only_files(self):
        for contents in ("", "\n\t // Só um comentário\n"):
            with self.subTest(contents=contents):
                self.source.write_text(contents, encoding="utf-8")
                self.assertFalse(Parser(self.source).has_more_instructions())

    def test_rejects_empty_operands_and_unclosed_labels(self):
        for contents in ("@", "()", "(LOOP"):
            with self.subTest(contents=contents):
                self.source.write_text(contents, encoding="utf-8")
                parser = Parser(self.source)
                parser.advance()
                with self.assertRaises(ValueError):
                    parser.symbol()
