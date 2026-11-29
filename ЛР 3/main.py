"""Точка входа игры «Судоку»."""

import pygame

from app import SudokuApp


if __name__ == "__main__":
    pygame.init()
    try:
        SudokuApp().run()
    finally:
        pygame.quit()
