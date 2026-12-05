import re
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

from hack_assembler.code.code import Code # type: ignore
from parser.parser import Parser
from symbol_table.symbol_table import SymbolTable

_SYMBOL_PATTERN = re.compile(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*")


def _validate_symbol(symbol):
    if _SYMBOL_PATTERN.fullmatch(symbol) is None:
        raise ValueError(f"Símbolo inválido: {symbol!r}.")


def _register_labels(parser, symbols):
    rom_address = 0
    while parser.has_more_instructions():
        parser.advance()
        if parser.instruction_type() == "L_INSTRUCTION":
            label = parser.symbol()
            _validate_symbol(label)
            if symbols.contains(label):
                raise ValueError(f"Rótulo já definido ou predefinido: {label!r}.")
            symbols.add_entry(label, rom_address)
        else:
            rom_address += 1

    if rom_address > 32768:
        raise ValueError("O programa excede as 32768 instruções da ROM.")


def assemble(fonte: Path):
    if fonte.suffix != ".asm":
        raise ValueError("O arquivo de entrada deve ser .asm")

    parser = Parser(fonte)
    symbols = SymbolTable()
    _register_labels(parser, symbols)
    parser.rewind()

    next_variable = 16
    binary = []
    while parser.has_more_instructions():
        parser.advance()
        kind = parser.instruction_type()

        if kind == "A_INSTRUCTION":
            operand = parser.symbol()
            if operand.isascii() and operand.isdecimal():
                value = int(operand.lstrip("0") or "0")
            else:
                _validate_symbol(operand)
                if not symbols.contains(operand):
                    symbols.add_entry(operand, next_variable)
                    next_variable += 1
                value = symbols.get_address(operand)
            if value > 32767:
                raise ValueError(f"Endereço @{operand} fora do intervalo de 0 a 32767.")
            binary.append(f"0{value:015b}\n")
        elif kind == "C_INSTRUCTION":
            comp = Code.comp(parser.comp())
            dest = Code.dest(parser.dest())
            jump = Code.jump(parser.jump())
            binary.append(f"111{comp}{dest}{jump}\n")

    output = fonte.with_suffix(".hack")
    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        temporary.write_text("".join(binary), encoding="ascii", newline="\n")
        temporary.replace(output)


def main():
    cli = ArgumentParser(description="Monta um programa Hack, resolvendo símbolos.")
    cli.add_argument("source", type=Path, metavar="arquivo.asm")
    args = cli.parse_args()

    try:
        assemble(args.source)
    except KeyError as error:
        cli.exit(1, f"{cli.prog}: Mnemônico inválido: {error}\n")
    except (OSError, ValueError) as error:
        cli.exit(1, f"{cli.prog}: {error}\n")
