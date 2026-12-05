import unittest

from hack_assembler.code.code import Code


class CodeTests(unittest.TestCase):
    def test_comp_distinguishes_a_and_m(self):
        for mnemonic, bits in (
            ("D+1", "0011111"),
            ("A-D", "0000111"),
            ("M-D", "1000111"),
            ("M+1", "1110111"),
        ):
            with self.subTest(mnemonic=mnemonic):
                self.assertEqual(Code.comp(mnemonic), bits)

    def test_dest_accepts_aliases_and_an_empty_field(self):
        for mnemonic, bits in (
            ("", "000"),
            ("MD", "011"),
            ("DM", "011"),
            ("AMD", "111"),
            ("ADM", "111"),
        ):
            with self.subTest(mnemonic=mnemonic):
                self.assertEqual(Code.dest(mnemonic), bits)

    def test_jump_accepts_an_empty_field(self):
        self.assertEqual(Code.jump(""), "000")
        self.assertEqual(Code.jump("JGT"), "001")
        self.assertEqual(Code.jump("JMP"), "111")

    def test_rejects_unknown_mnemonics(self):
        for lookup in (Code.comp, Code.dest, Code.jump):
            with self.subTest(field=lookup.__name__):
                with self.assertRaises(KeyError):
                    lookup("INVALIDO")
