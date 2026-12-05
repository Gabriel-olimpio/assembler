class Parser:
    def __init__(self, nome_arquivo):
        self._lines = []
        with open(nome_arquivo, encoding="utf-8") as source:
            for line in source:
                instruction = "".join(line.partition("//")[0].split())
                if instruction:
                    self._lines.append(instruction)
        self._index = -1

    def rewind(self):
        self._index = -1

    def has_more_instructions(self):
        return self._index + 1 < len(self._lines)

    def advance(self):
        self._index += 1
        self._current = self._lines[self._index]

    def instruction_type(self):
        if self._current.startswith("@"):
            return "A_INSTRUCTION"
        if self._current.startswith("("):
            return "L_INSTRUCTION"
        return "C_INSTRUCTION"

    def symbol(self):
        if self._current.startswith("@") and len(self._current) > 1:
            return self._current[1:]
        if self._current.startswith("(") and self._current.endswith(")"):
            label = self._current[1:-1]
            if label:
                return label
        raise ValueError(f"Instrução A ou rótulo inválido: {self._current!r}")

    def dest(self):
        dest, separator, _ = self._current.partition("=")
        return dest if separator else ""

    def comp(self):
        expression = self._current.partition(";")[0]
        return expression.split("=", 1)[-1]

    def jump(self):
        return self._current.partition(";")[2]
