# Т118 / ПМ1 / РО 1.1 / Лабораторная №2 (усложнённая версия)
# Вариант 21. Занятые клетки на схеме.
# Яненко Матвей Александрович
#
# ВХОД:
#   rows, cols  - размеры схемы (нумерация с 1);
#   occupied    - список начальных занятых клеток [(ряд, колонка), ...];
#   commands    - список команд, выполняются по порядку:
#       ("occupy", r, c)          - занять свободную клетку
#       ("free", r, c)            - освободить занятую клетку
#       ("move", r1, c1, r2, c2)  - пересадить из (r1, c1) в (r2, c2)
#       ("free_cols", r)          - запрос: свободные колонки ряда r
#
# ВЫХОД:
#   список ответов в порядке команд:
#       occupy / free / move -> True («да») или False («нет»)
#       free_cols            -> список номеров колонок по возрастанию
#                               или None, если ряда нет на схеме.
#
# АЛГОРИТМ:
#   1. Хранить занятые клетки в множестве occupied (пары (ряд, колонка)).
#   2. Для каждой команды проверить условия (координаты в схеме,
#      клетка занята/свободна). Если не выполнены - ответ False,
#      данные не меняются, переходим к следующей команде.
#   3. Иначе изменить множество и ответить True.
#   4. free_cols: если ряд неверный - None, иначе колонки 1..C,
#      которых нет в множестве.
#   Множество живёт между командами - это и есть состояние программы.
#
# СРАВНЕНИЕ СПОСОБОВ ХРАНЕНИЯ (на примере «Пересадить» и «Свободные?»):
#   Способ А - множество занятых пар (выбран):
#     Пересадить: 2 проверки по множеству (есть источник, нет цели),
#       затем remove + add - O(1).
#       Нужно изменить 2 элемента множества.
#     Свободные?: нужно ПЕРЕБРАТЬ колонки 1..C ряда и проверить каждую - O(C).
#   Способ Б - двумерный список R x C из True/False:
#     Пересадить: проверить grid[r1][c1] и grid[r2][c2], затем
#       записать False и True - O(1). Нужно изменить 2 ячейки.
#     Свободные?: нужно пройти по строке grid[r] и собрать индексы
#       False - O(C), зато без поиска по множеству.
#   Вывод: операции одинаковы по скорости; множество экономнее
#   при большой разреженной схеме, таблица нагляднее и проще для запроса ряда.


def process(rows, cols, occupied, commands):
    busy = set(occupied)

    def inside(r, c):
        return 1 <= r <= rows and 1 <= c <= cols

    answers = []
    for cmd in commands:
        name = cmd[0]
        if name == "occupy":
            r, c = cmd[1], cmd[2]
            if inside(r, c) and (r, c) not in busy:
                busy.add((r, c))
                answers.append(True)
            else:
                answers.append(False)
        elif name == "free":
            r, c = cmd[1], cmd[2]
            if inside(r, c) and (r, c) in busy:
                busy.remove((r, c))
                answers.append(True)
            else:
                answers.append(False)
        elif name == "move":
            r1, c1, r2, c2 = cmd[1:]
            if (inside(r1, c1) and inside(r2, c2)
                    and (r1, c1) in busy and (r2, c2) not in busy):
                busy.remove((r1, c1))
                busy.add((r2, c2))
                answers.append(True)
            else:
                answers.append(False)  # в т.ч. перенос в ту же клетку
        elif name == "free_cols":
            r = cmd[1]
            if 1 <= r <= rows:
                answers.append([c for c in range(1, cols + 1)
                                if (r, c) not in busy])
            else:
                answers.append(None)
    return answers


# ----- Проверки: ожидаемое записано ДО запуска -----
tests = [
    ("Проверка 01", 2, 4, [(1, 2), (2, 1)],
     [("move", 1, 2, 2, 1), ("free_cols", 1), ("move", 1, 2, 2, 3),
      ("free_cols", 1), ("free_cols", 2)],
     [False, [1, 3, 4], True, [1, 2, 3, 4], [2, 4]]),
    ("Проверка 02", 1, 1, [],
     [("occupy", 1, 1), ("occupy", 1, 2), ("free_cols", 1),
      ("free", 1, 1), ("free_cols", 2)],
     [True, False, [], True, None]),
    ("Своя: перенос в ту же клетку", 2, 2, [(1, 1)],
     [("move", 1, 1, 1, 1), ("free_cols", 1), ("move", 1, 1, 3, 1),
      ("free", 2, 2), ("free_cols", 1)],
     [False, [2], False, False, [2]]),
]

for title, R, C, start, cmds, expected in tests:
    actual = process(R, C, start, cmds)
    print(title)
    print("  ожидалось:", expected)
    print("  фактически:", actual)
    print("  ", "OK" if actual == expected else "ОШИБКА")
