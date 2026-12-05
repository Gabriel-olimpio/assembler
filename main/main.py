from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

from hack_assembler.code.code import Code # type: ignore
from parser.parser import Parser


def assemble(fonte: Path):
    if fonte.suffix != ".asm":
        raise ValueError("O arquivo de entrada deve ser .asm")

    parser = Parser(fonte)
    binary = []
    while parser.has_more_instructions():
        parser.advance()
        kind = parser.instruction_type()

        if kind == "A_INSTRUCTION":
            operand = parser.symbol()
            if not (operand.isascii() and operand.isdecimal()):
                raise ValueError(f"A instrução @{operand} precisa de um numero decimal.")
            value = int(operand)
            if value > 32767:
                raise ValueError(f"Endereço @{operand} fora do intervalo de 0 a 32767.")
            binary.append(f"0{value:015b}\n")
        elif kind == "C_INSTRUCTION":
            comp = Code.comp(parser.comp())
            dest = Code.dest(parser.dest())
            jump = Code.jump(parser.jump())
            binary.append(f"111{comp}{dest}{jump}\n")
        else:
            raise ValueError("A etapa sem simbolos não aceita declarações de rótulos.")

    output = fonte.with_suffix(".hack")
    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        temporary.write_text("".join(binary), encoding="ascii", newline="\n")
        temporary.replace(output)


def main():
    cli = ArgumentParser(description="Monta um programa Hack sem símbolos.")
    cli.add_argument("source", type=Path, metavar="arquivo.asm")
    args = cli.parse_args()

    try:
        assemble(args.source)
    except KeyError as error:
        cli.exit(1, f"{cli.prog}: Mnemônico inválido: {error}\n")
    except (OSError, ValueError) as error:
        cli.exit(1, f"{cli.prog}: {error}\n")
