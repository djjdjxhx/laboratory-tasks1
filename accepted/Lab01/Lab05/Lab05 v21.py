
#ЛР №5, карточка «План и факт отгрузки». Яненко Матвей Александрович.

#Вход: список команд ("ADD", id, t, запись), ("EDIT", id, t, запись),
#("DROP", id), ("REPORT",), ("REPORT", L, R), ("CHECK",), ("CHECK", L, R).
#Запись: ("план" или "факт", (код, количество)).
#Выход: список ответов: True/False, отчёт [(код, недостача)], сумма или None.
#Хранение: словарь {id: (t, запись)} хранит записи и порядок, set хранит занятые ID.
#Способ 1: один проход, разность план - факт копится в словаре, сортировка.
#Способ 2: собрать коды, для каждого заново пройти все записи, сортировка.
#Выбран способ 1 (меньше проходов). Способ 2 нужен для сверки и при малом объёме.



def sort_key(pair):
    
    return (-pair[1], pair[0])


def valid_record(record):
    
    if not isinstance(record, (tuple, list)) or len(record) != 2:
        return False
    kind, item = record
    if kind not in ("план", "факт"):
        return False
    if not isinstance(item, (tuple, list)) or len(item) != 2:
        return False
    code, qty = item
    if not code or isinstance(qty, bool) or not isinstance(qty, int) or qty < 0:
        return False
    return True


def report_grouped(records):
#1 способ 
    balance = {}
    for kind, (code, qty) in records:
        if code not in balance:
            balance[code] = 0
        if kind == "план":
            balance[code] += qty
        else:
            balance[code] -= qty

    result = [(code, diff) for code, diff in balance.items() if diff > 0]
    result.sort(key=sort_key)
    return result


def report_rescan(records):
#Способ 2
    codes = []
    for _, (code, _) in records:
        if code not in codes:
            codes.append(code)

    result = []
    for current in codes:
        diff = 0
        for kind, (code, qty) in records:
            if code == current:
                if kind == "план":
                    diff += qty
                else:
                    diff -= qty
        if diff > 0:
            result.append((current, diff))
    result.sort(key=sort_key)
    return result


def select_records(journal, command):

    records = []
    for t, record in journal.values():
        if len(command) == 1:
            records.append(record)
        elif command[1] <= t < command[2]:
            records.append(record)
    return records


def total_shortage(report):
#сумма всех недостачь
    total = 0
    for _, shortage in report:
        total += shortage
    return total


def run_log(commands, second=False):
    
    journal = {}
    used_ids = set()
    answers = []

    for command in commands:
        name = command[0]

        if name == "ADD":
            _, rec_id, t, record = command
            if rec_id in used_ids or not valid_record(record):
                answers.append(False)
            else:
                journal[rec_id] = (t, record)
                used_ids.add(rec_id)
                answers.append(True)

        elif name == "EDIT":
            _, rec_id, t, record = command
            if rec_id in journal and valid_record(record):
                journal[rec_id] = (t, record)
                answers.append(True)
            else:
                answers.append(False)

        elif name == "DROP":
            rec_id = command[1]
            if rec_id in journal:
                del journal[rec_id]
                answers.append(True)
            else:
                answers.append(False)

        else:  # REPORT или CHECK
            if len(command) == 3 and command[1] >= command[2]:
                answers.append(None)
            else:
                records = select_records(journal, command)
                report = report_rescan(records) if second else report_grouped(records)
                if name == "REPORT":
                    answers.append(report)
                else:
                    answers.append(total_shortage(report))

    return answers


def run_tests():
    a = ("план", ("A", 5))
    tests = [
        # А: цепочка из карточки
        ([("ADD", 1, 1, ("план", ("A", 3))), ("ADD", 2, 2, ("план", ("A", 2))),
          ("ADD", 3, 3, ("план", ("B", 2))), ("ADD", 4, 1, ("факт", ("A", 4))),
          ("ADD", 5, 2, ("факт", ("C", 5))), ("REPORT",), ("REPORT", 1, 3),
          ("CHECK",), ("CHECK", 1, 3)],
         [True] * 5 + [[("B", 2), ("A", 1)], [("A", 1)], 3, 1]),
        # Б: EDIT и DROP меняют отчёт
        ([("ADD", 1, 1, a), ("REPORT",), ("EDIT", 1, 1, ("план", ("A", 8))),
          ("REPORT",), ("DROP", 1), ("REPORT",)],
         [True, [("A", 5)], True, [("A", 8)], True, []]),
        # В: повтор ID, отсутствующий ID и битая запись
        ([("ADD", 1, 1, a), ("REPORT",), ("ADD", 1, 2, a), ("DROP", 9),
          ("REPORT",), ("ADD", 2, 2, a), ("ADD", 3, 2, ("ошибка", ("A", 1)))],
         [True, [("A", 5)], False, False, [("A", 5)], True, False]),
        # Г: ноль, повторы кода, неверный период
        ([("ADD", 1, 0, ("план", ("A", 0))), ("ADD", 2, 1, ("план", ("B", 2))),
          ("ADD", 3, 2, ("план", ("B", 3))), ("REPORT",), ("CHECK",),
          ("REPORT", 5, 5), ("CHECK", 5, 1)],
         [True, True, True, [("B", 5)], 5, None, None]),
    ]
    for name, (commands, expected) in zip("АБВГ", tests):
        first = run_log(commands)
        second = run_log(commands, True)
        same_reports = all(
            first[i] == second[i]
            for i, cmd in enumerate(commands)
            if cmd[0] == "REPORT" and not (len(cmd) == 3 and cmd[1] >= cmd[2])
        )
        print("Проверка", name)
        print("  ожидалось:", expected)
        print("  способ 1: ", first)
        print("  способ 2: ", second)
        print("  итог:", "OK" if first == expected == second and same_reports else "ОШИБКА")


if __name__ == "__main__":
    run_tests()
    
