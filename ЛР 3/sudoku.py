"""Заготовка головоломки, проверка поля и размеров окна."""

from random import choice


# Нули обозначают пустые клетки исходной головоломки.
PUZZLE = (
    "530070000"
    "600195000"
    "098000060"
    "800060003"
    "400803001"
    "700020006"
    "060000280"
    "000419005"
    "000080079"
)
DIGITS = set("123456789")
MIN_WIDTH, MIN_HEIGHT = 400, 440


def new_puzzle() -> str:
    """Меняет расположение клеток отражениями и транспонированием."""
    rows = [PUZZLE[i:i + 9] for i in range(0, 81, 9)]
    if choice((True, False)):
        # При транспонировании строки и столбцы меняются местами.
        rows = list(zip(*rows))
    if choice((True, False)):
        rows.reverse()
    if choice((True, False)):
        rows = [row[::-1] for row in rows]
    return "".join("".join(row) for row in rows)


def check_board(board: list[str]) -> str:
    rows = [board[i:i + 9] for i in range(0, 81, 9)]
    columns = list(zip(*rows))
    blocks = [
        [rows[row + y][col + x] for y in range(3) for x in range(3)]
        for row in range(0, 9, 3)
        for col in range(0, 9, 3)
    ]
    # Проверяем повторы даже на незаполненном поле.
    for group in [*rows, *columns, *blocks]:
        filled = [value for value in group if value]
        if len(filled) != len(set(filled)):
            return "Повтор цифры в строке, столбце или блоке."
    if "" in board:
        return "Без повторов. Заполните пустые клетки."
    if all(set(row) == DIGITS for row in rows):
        return "Готово! Судоку решено."
    return "Допустимы только цифры от 1 до 9."


def parse_size(value: str, max_width: int, max_height: int) -> tuple[int, int]:
    width, height = map(int, value.lower().replace("×", "x").split("x"))
    if not (MIN_WIDTH <= width <= max_width
            and MIN_HEIGHT <= height <= max_height):
        raise ValueError("Размер вне допустимого диапазона")
    return width, height
