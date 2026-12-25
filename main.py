import argparse
from pathlib import Path

from interpreter import Interpreter
from lexer import ProgramError
from parser import compile_source


def main():
    parser = argparse.ArgumentParser(description="Интерпретатор 4-2-2-Б")
    parser.add_argument("file", help="Путь к файлу .alg")
    parser.add_argument("--step", action="store_true", help="Пошаговое выполнение")
    args = parser.parse_args()
    try:
        code, symbols = compile_source(Path(args.file).read_text(encoding="utf-8"))
        print("Синтаксический анализ успешно завершён")
        vm = Interpreter(code, symbols)
        if args.step:
            while vm.pc < len(code):
                vm.show_code(current=vm.pc)
                print("Переменные:", vm.variables, "Стек:", vm.stack)
                input("Enter для следующего шага ")
                vm.step()
        else:
            vm.show_code()
            vm.run()
        print("Переменные:", vm.variables)
    except EOFError:
        print("Ошибка: ввод завершён во время пошагового выполнения")
        return 1
    except KeyboardInterrupt:
        print("\nВыполнение прервано")
        return 130
    except (ProgramError, OSError, ValueError) as error:
        print("Ошибка:", error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
