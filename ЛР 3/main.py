"""Судоку с графическим интерфейсом Pygame."""

from random import choice

import pygame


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


class SudokuApp:
    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((460, 500), pygame.RESIZABLE)
        pygame.display.set_caption("Судоку")
        self.font = pygame.font.SysFont("segoeui", 17)
        self.number = pygame.font.SysFont("segoeui", 24)
        self.menu = ""
        self.size_text = ""
        self.selected = 0
        self.start_game()

    def start_game(self) -> None:
        self.puzzle = new_puzzle()
        self.reset_game()

    def reset_game(self) -> None:
        self.board = ["" if digit == "0" else digit for digit in self.puzzle]
        self.selected = self.board.index("")
        self.status = "Выберите клетку и введите цифру 1–9."

    def select_menu(self, name: str) -> None:
        self.menu = "" if self.menu == name else name
        if self.menu == "Настройки":
            width, height = self.screen.get_size()
            self.size_text = f"{width}x{height}"

    def draw_text(self, value, position, font=None) -> None:
        self.screen.blit((font or self.font).render(value, True, "#18202a"),
                         position)

    def button(self, label, x, y, width, action) -> None:
        rect = pygame.Rect(x, y, width, 32)
        pygame.draw.rect(self.screen, "#e0e6ed", rect)
        self.draw_text(label, (x + 8, y + 4))
        self.buttons.append((rect, action))

    def draw(self) -> None:
        self.screen.fill("#f4f6f8")
        self.buttons = []
        width, height = self.screen.get_size()
        cell = max(1, min(width - 24, height - 112) // 9)
        x, y = (width - 9 * cell) // 2, 56
        self.field = pygame.Rect(x, y, 9 * cell, 9 * cell)
        for index, digit in enumerate(self.board):
            row, col = divmod(index, 9)
            rect = pygame.Rect(x + col * cell, y + row * cell, cell, cell)
            color = "#e0e6ed" if self.puzzle[index] != "0" else "#ffffff"
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, "#a5aeb9", rect, 1)
            if index == self.selected:
                pygame.draw.rect(self.screen, "#2869a4", rect.inflate(-4, -4), 2)
            surface = self.number.render(digit, True, "#18202a")
            self.screen.blit(surface, surface.get_rect(center=rect.center))
        for offset in range(0, 10, 3):
            delta = min(offset * cell, 9 * cell - 1)
            pygame.draw.line(self.screen, "#303a47",
                             (x + delta, y), (x + delta, y + 9 * cell - 1), 2)
            pygame.draw.line(self.screen, "#303a47",
                             (x, y + delta), (x + 9 * cell - 1, y + delta), 2)
        self.draw_text(self.status, (12, height - 36))
        for index, name in enumerate(("Игра", "Настройки", "Правила")):
            self.button(name, 12 + index * 100, 12, 96,
                        lambda name=name: self.select_menu(name))
        self.button("Проверить", 312, 12, 86, self.check)
        if not self.menu:
            return
        pygame.draw.rect(self.screen, "#f4f6f8", (12, 50, 376, 110))
        if self.menu == "Игра":
            self.button("Новая игра", 20, 58, 110, self.start_game)
            self.button("Очистить", 138, 58, 110, self.reset_game)
            self.button("Выход", 256, 58, 110, self.stop)
        elif self.menu == "Настройки":
            self.draw_text("Ширина × высота", (20, 58))
            self.draw_text(self.size_text + "▏", (20, 87))
            self.button("Применить", 240, 82, 110, self.apply_size)
        else:
            self.draw_text("Заполните поле цифрами от 1 до 9.", (20, 58))
            self.draw_text("Цифры не повторяются в строках,", (20, 84))
            self.draw_text("столбцах и блоках 3×3.", (20, 110))

    def check(self) -> None:
        self.status = check_board(self.board)

    def apply_size(self) -> None:
        try:
            desktop_width, desktop_height = pygame.display.get_desktop_sizes()[0]
            width, height = parse_size(
                self.size_text, desktop_width, desktop_height
            )
            self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        except (ValueError, pygame.error):
            self.status = "Неверный размер окна. Пример: 460x500."

    def stop(self) -> None:
        self.running = False

    def click(self, position) -> None:
        for rect, action in self.buttons:
            if rect.collidepoint(position):
                if rect.top >= 50:
                    self.menu = ""
                action()
                return
        if not self.menu and self.field.collidepoint(position):
            cell = self.field.width // 9
            col = (position[0] - self.field.x) // cell
            row = (position[1] - self.field.y) // cell
            self.selected = row * 9 + col
        self.menu = ""

    def key(self, event) -> None:
        if event.key == pygame.K_ESCAPE:
            self.menu = ""
        elif self.menu == "Настройки":
            if event.key == pygame.K_RETURN:
                self.menu = ""
                self.apply_size()
            elif event.key == pygame.K_BACKSPACE:
                self.size_text = self.size_text[:-1]
            elif event.key == pygame.K_DELETE:
                self.size_text = ""
            elif event.unicode and event.unicode in "0123456789xX×":
                self.size_text = (self.size_text + event.unicode)[:12]
        elif not self.menu:
            row, col = divmod(self.selected, 9)
            moves = {
                pygame.K_LEFT: (0, -1), pygame.K_RIGHT: (0, 1),
                pygame.K_UP: (-1, 0), pygame.K_DOWN: (1, 0),
            }
            if event.key in moves:
                dy, dx = moves[event.key]
                row = min(8, max(0, row + dy))
                col = min(8, max(0, col + dx))
                self.selected = row * 9 + col
            elif self.puzzle[self.selected] == "0":
                if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    self.board[self.selected] = ""
                    self.status = ""
                elif event.unicode in DIGITS:
                    self.board[self.selected] = event.unicode
                    self.status = ""
                elif event.unicode:
                    self.status = "Допустимы только цифры от 1 до 9."

    def run(self) -> None:
        self.running = True
        clock = pygame.time.Clock()
        self.draw()
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.stop()
                elif event.type == pygame.KEYDOWN:
                    self.key(event)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.click(event.pos)
                elif event.type == pygame.VIDEORESIZE:
                    width = max(MIN_WIDTH, event.w)
                    height = max(MIN_HEIGHT, event.h)
                    if (width, height) != event.size:
                        self.screen = pygame.display.set_mode(
                            (width, height), pygame.RESIZABLE
                        )
            self.draw()
            pygame.display.flip()
            clock.tick(30)


if __name__ == "__main__":
    pygame.init()
    try:
        SudokuApp().run()
    finally:
        pygame.quit()
