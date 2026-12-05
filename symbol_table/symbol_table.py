class SymbolTable:
    def __init__(self):
        self._addresses = {f"R{address}": address for address in range(16)}
        self._addresses.update({
            "SP": 0,
            "LCL": 1,
            "ARG": 2,
            "THIS": 3,
            "THAT": 4,
            "SCREEN": 16384,
            "KBD": 24576,
        })

    def add_entry(self, symbol: str, address: int):
        self._addresses[symbol] = address

    def contains(self, symbol: str) -> bool:
        return symbol in self._addresses

    def get_address(self, symbol: str) -> int:
        return self._addresses[symbol]
