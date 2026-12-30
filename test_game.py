"""Тесты одного раунда игры «Угадай число».

Функция game.play(secret) ведёт раунд через input() и print().
В тестах ответы игрока подставляются вместо input(), а вывод перехватывается.
"""

import contextlib
import io
import unittest
from unittest import mock

import game


EOF = object()


class OneRoundTests(unittest.TestCase):
    def play(self, secret, answers):
        """Запустить раунд с загаданным числом secret и ответами answers.

        Возвращает полный вывод, куски вывода после каждого ответа
        и список неиспользованных ответов.
        """
        answers = list(answers)
        snapshots = []
        out = io.StringIO()

        def fake_input(prompt=""):
            print(prompt, end="")
            snapshots.append(out.getvalue())
            if not answers:
                raise AssertionError(
                    "Игра запросила больше ответов, чем было подготовлено"
                )
            answer = answers.pop(0)
            if answer is EOF:
                raise EOFError
            return answer

        with mock.patch("builtins.input", side_effect=fake_input):
            with contextlib.redirect_stdout(out):
                game.play(secret)

        full_output = out.getvalue()
        bounds = [len(snapshot) for snapshot in snapshots] + [len(full_output)]
        segments = [
            full_output[bounds[i]:bounds[i + 1]] for i in range(len(snapshots))
        ]
        return full_output, segments, answers

    def test_hint_more_then_less_and_remaining_attempts(self):
        """На 30 при секрете 42 — «больше», на 50 — «меньше» и 5 попыток."""
        out, segments, rest = self.play(42, ["30", "50", "42"])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 3)
        self.assertIn("больше", segments[0].lower())
        self.assertNotIn("меньше", segments[0].lower())
        self.assertIn("меньше", segments[1].lower())
        self.assertNotIn("больше", segments[1].lower())
        self.assertRegex(
            out.lower(),
            r"5\s+попыт|попыт[а-я]*\s*:?\s*5\b",
            "После двух ходов должно остаться 5 попыток",
        )

    def test_invalid_input_is_rejected_without_spending_attempt(self):
        """Пустая строка, слова, дробь и выход за границы не тратят попытку."""
        invalid_answers = ["", "кот", "сто", "2.5", "0", "101"]
        out, segments, rest = self.play(42, invalid_answers + ["42"])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), len(invalid_answers) + 1)
        self.assertIn(
            "цел",
            out.lower(),
            "Сообщение об ошибке должно объяснять, что нужно целое число",
        )

        final_output = segments[-1].lower()
        self.assertIn("побед", final_output)
        self.assertRegex(
            final_output,
            r"\b1\b",
            "Победа после отклонённых ответов должна засчитаться с 1 попытки",
        )

    def test_whitespace_around_answer_is_ignored(self):
        """Пробелы по краям ответа не мешают угадать число."""
        _, segments, rest = self.play(42, ["  42  "])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 1)
        self.assertIn("побед", segments[-1].lower())

    def test_secret_one_can_be_guessed(self):
        """Число 1 — допустимый секрет и допустимый ответ."""
        _, segments, rest = self.play(1, ["  1  "])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 1)
        self.assertIn("побед", segments[-1].lower())

    def test_secret_hundred_can_be_guessed(self):
        """Число 100 — допустимый секрет и допустимый ответ."""
        _, segments, rest = self.play(100, ["100"])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 1)
        self.assertIn("побед", segments[-1].lower())

    def test_zero_and_101_are_rejected_but_100_is_accepted(self):
        """Границы: 0 и 101 отклоняются, 100 принимается."""
        _, segments, rest = self.play(100, ["0", "101", "100"])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 3)
        final_output = segments[-1].lower()
        self.assertIn("побед", final_output)
        self.assertRegex(
            final_output,
            r"\b1\b",
            "Ответы 0 и 101 не должны расходовать попытку",
        )

    def test_win_on_last_attempt(self):
        """Шесть промахов и победа на седьмом ходу."""
        _, segments, rest = self.play(42, ["10"] * 6 + ["42"])

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 7)
        final_output = segments[-1].lower()
        self.assertIn("побед", final_output)
        self.assertRegex(
            final_output,
            r"\b7\b",
            "При победе на седьмом ходу нужно вывести 7 использованных попыток",
        )

    def test_loss_after_seven_misses(self):
        """Семь промахов — поражение с раскрытием числа, восьмого хода нет."""
        _, segments, rest = self.play(42, ["10"] * 7)

        self.assertEqual(rest, [])
        self.assertEqual(len(segments), 7)
        final_output = segments[-1].lower()
        self.assertIn("пораж", final_output)
        self.assertIn("42", final_output)
        self.assertNotIn("побед", final_output)

    def test_exit_command_in_any_case_ends_round(self):
        """Команда «выход» в любом регистре завершает раунд без победы и поражения."""
        for command in ("выход", "ВЫХОД", "ВыХод"):
            with self.subTest(command=command):
                out, segments, rest = self.play(42, [command, "42"])

                self.assertEqual(len(segments), 1)
                self.assertEqual(
                    rest,
                    ["42"],
                    "После команды «выход» игра не должна запрашивать ввод",
                )
                self.assertNotIn("побед", out.lower())
                self.assertNotIn("пораж", out.lower())

    def test_end_of_input_ends_round_without_error(self):
        """Конец ввода завершает раунд без ошибки, победы и поражения."""
        out, segments, rest = self.play(42, [EOF, "42"])

        self.assertEqual(len(segments), 1)
        self.assertEqual(rest, ["42"])
        self.assertNotIn("побед", out.lower())
        self.assertNotIn("пораж", out.lower())

    def test_win_uses_single_attempt_number(self):
        """Победа с первого раза сообщает об одной использованной попытке."""
        _, segments, rest = self.play(42, ["42"])

        self.assertEqual(rest, [])
        final_output = segments[-1].lower()
        self.assertIn("побед", final_output)
        self.assertRegex(final_output, r"\b1\b")


if __name__ == "__main__":
    unittest.main()
