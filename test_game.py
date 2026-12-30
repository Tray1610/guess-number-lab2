"""Тесты одного раунда игры «Угадай число»."""

import io
import unittest
from unittest.mock import patch

import game


class OneRoundTests(unittest.TestCase):
    def run_round(self, secret, answers):
        """Играет раунд и возвращает (вывод, остаток ввода)."""
        stdin = io.StringIO("\n".join(answers + [""]))
        stdout = io.StringIO()
        with patch("sys.stdin", stdin), patch("sys.stdout", stdout):
            game.play(secret)
        return stdout.getvalue(), stdin.read()

    def assert_in_order(self, text, *fragments):
        position = -1
        for fragment in fragments:
            position = text.find(fragment, position + 1)
            self.assertNotEqual(position, -1, f"Нет фрагмента: {fragment}")

    def test_hint_more_then_less_and_remaining_attempts(self):
        out, left = self.run_round(42, ["30", "50", "42"])
        self.assertEqual(left, "")
        self.assert_in_order(
            out,
            "Осталось попыток: 7",
            "Загаданное число больше.",
            "Осталось попыток: 6",
            "Загаданное число меньше.",
            "Осталось попыток: 5",
            "Победа!",
            "Использовано попыток: 3",
        )

    def test_invalid_input_is_rejected_without_spending_attempt(self):
        invalid = ["", "кот", "сто", "2.5", "0", "101", "²", "9" * 5000]
        out, _ = self.run_round(42, invalid + ["42"])
        self.assertEqual(out.count("Ошибка:"), len(invalid))
        self.assertIn("Использовано попыток: 1.", out)

    def test_whitespace_around_answer_is_ignored(self):
        out, _ = self.run_round(42, ["  42  "])
        self.assertIn("Использовано попыток: 1.", out)

    def test_secret_one_can_be_guessed(self):
        out, _ = self.run_round(1, ["  1  "])
        self.assertIn("Победа! Вы угадали число 1. Использовано попыток: 1.", out)

    def test_secret_hundred_can_be_guessed(self):
        out, _ = self.run_round(100, ["100"])
        self.assertIn("Победа! Вы угадали число 100. Использовано попыток: 1.", out)

    def test_zero_and_101_are_rejected_but_100_is_accepted(self):
        out, _ = self.run_round(100, ["0", "101", "100"])
        self.assertEqual(out.count("Ошибка:"), 2)
        self.assertIn("Использовано попыток: 1.", out)

    def test_win_on_last_attempt(self):
        out, left = self.run_round(42, ["10"] * 6 + ["42"])
        self.assertEqual(left, "")
        self.assertEqual(out.count("Ваш ответ"), 7)
        self.assertEqual(out.count("Загаданное число больше."), 6)
        self.assertIn("Использовано попыток: 7.", out)

    def test_loss_after_seven_misses(self):
        out, left = self.run_round(42, ["10"] * 7 + ["1"])
        self.assertEqual(out.count("Ваш ответ"), 7)
        self.assertEqual(left, "1\n")
        self.assertIn("Поражение! Загаданное число: 42.", out)
        self.assertNotIn("Победа", out)

    def test_exit_command_in_any_case_ends_round(self):
        for command in ("выход", "ВЫХОД", "ВыХод"):
            with self.subTest(command=command):
                out, left = self.run_round(42, [command, "42"])
                self.assertEqual(out.count("Ваш ответ"), 1)
                self.assertEqual(left, "42\n")
                self.assertNotIn("Победа", out)
                self.assertNotIn("Поражение", out)

    def test_end_of_input_ends_round_without_error(self):
        out, _ = self.run_round(42, [])
        self.assertEqual(out.count("Ваш ответ"), 1)
        self.assertNotIn("Победа", out)
        self.assertNotIn("Поражение", out)
