"""Two-pass assembler for the Hack computer.

Usage:  python assembler.py Box.asm      (creates Box.hack)
"""
import re
import sys

# Personal number: the last two digits of the roll number.
K = 41

COMP = {  # a-bit followed by c1..c6
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101",
}

DEST = {"": "000", "M": "001", "D": "010", "MD": "011", "DM": "011",
        "A": "100", "AM": "101", "MA": "101", "AD": "110", "DA": "110",
        "AMD": "111", "ADM": "111"}

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
PREDEFINED.update({f"R{i}": i for i in range(16)})

# A symbol may not start with a digit
SYMBOL = re.compile(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*")


class AsmError(Exception):
    def __init__(self, line_number, message):
        super().__init__(f"Line {line_number}: {message}")


def clean(source):
    """Remove comments, spaces and blank lines. Keep original line numbers."""
    result = []
    for number, line in enumerate(source.splitlines(), start=1):
        code = "".join(line.split("//")[0].split())
        if code:
            result.append((number, code))
    return result


def first_pass(lines):
    """Record the ROM address of every label."""
    labels = {}
    instructions = []
    for number, code in lines:
        if code.startswith("("):
            name = code[1:-1]
            if not code.endswith(")") or not SYMBOL.fullmatch(name):
                raise AsmError(number, "invalid label")
            if name in PREDEFINED:
                raise AsmError(number, f"label {name} is a reserved symbol")
            if name in labels:
                # Extra feature for K mod 3 == 2
                if K % 3 == 2:
                    print(f"Warning: Line {number}: label {name} "
                          "is written twice (first one is used)")
            else:
                labels[name] = len(instructions)
        else:
            instructions.append((number, code))
    return labels, instructions


def second_pass(labels, instructions):
    """Translate every instruction into 16 bits."""
    symbols = {**PREDEFINED, **labels}
    variables = {}
    next_address = 16
    output = []

    for number, code in instructions:
        if code.startswith("@"):  # A-instruction
            value = code[1:]
            if re.fullmatch(r"[0-9]+", value):
                address = int(value)
                if address > 32767:
                    raise AsmError(number, "number is larger than 32767")
            elif SYMBOL.fullmatch(value):
                if value not in symbols:  # new variable
                    symbols[value] = variables[value] = next_address
                    next_address += 1
                address = symbols[value]
            else:
                raise AsmError(number, "invalid instruction")
            output.append(format(address, "016b"))
        else:  # C-instruction: dest=comp;jump
            dest, equals, rest = code.rpartition("=")
            comp, semicolon, jump = rest.partition(";")
            if (comp not in COMP or dest not in DEST or jump not in JUMP
                    or (equals and not dest) or (semicolon and not jump)):
                raise AsmError(number, "invalid instruction")
            output.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])

    return output, variables


def save_symbols(labels, variables, path="symbols.txt"):
    """Extra feature for K mod 3 == 0."""
    with open(path, "w") as file:
        file.write("Labels (ROM address)\n")
        for name, address in labels.items():
            file.write(f"{name} {address}\n")
        file.write("\nVariables (RAM address)\n")
        for name, address in variables.items():
            file.write(f"{name} {address}\n")


def assemble(path):
    with open(path) as file:
        lines = clean(file.read())
    labels, instructions = first_pass(lines)
    output, variables = second_pass(labels, instructions)

    out_path = path[:-4] + ".hack"
    with open(out_path, "w") as file:
        file.write("".join(bits + "\n" for bits in output))
    if K % 3 == 0:
        save_symbols(labels, variables)
    print(f"Created {out_path} ({len(output)} instructions)")


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        sys.exit("Usage: python assembler.py Program.asm")
    try:
        assemble(sys.argv[1])
    except AsmError as error:
        # Extra feature for K mod 3 == 1: clear message instead of a crash
        if K % 3 == 1:
            sys.exit(str(error))
        raise


if __name__ == "__main__":
    main()
