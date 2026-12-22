# Лабораторная работа №4, вариант 21 (Яненко Матвей Александрович)
# Задача: «Свободный квадрат на схеме»
#
# Прежнее правило (ЛР №3): квадрат k x k подходит, если в нём нет занятых клеток.
# Новое правило: квадрат подходит, если занятых клеток в нём не больше allowed.
# Если подходящих квадратов нет, функция возвращает пустой список [].
# allowed - целое число >= 0: сколько занятых клеток разрешено в квадрате.


def solve(R, C, occupied, k, allowed):
    busy = set(tuple(cell) for cell in occupied)  
    result = []

    for r in range(1, R - k + 2):          
        for c in range(1, C - k + 2):      
            count = 0                      
            for dr in range(k):
                for dc in range(k):
                    if (r + dr, c + dc) in busy:
                        count += 1
            
            if count <= allowed:
                result.append((r, c))
    return result


def check(name, args, expected):
    got = solve(*args)
    print(f"Проверка {name}: solve{args}")
    print(f"  Ожидал {expected}; получил {got}; "
          f"{'совпало' if got == expected else 'НЕ СОВПАЛО'}")


if __name__ == "__main__":
    
    check("А", (3, 4, [(2, 2)], 2, 0), [(1, 3), (2, 3)])

    
    check("Б", (3, 4, [(2, 2)], 2, 1),
          [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)])
    
    
    check("В", (2, 3, [(1, 1), (2, 2)], 2, 1), [(1, 2)])
    
