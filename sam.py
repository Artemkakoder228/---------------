import turtle, math, cmath

# === Налаштування ===
t = turtle.Turtle()
t.hideturtle()
t.speed(0)
turtle.tracer(0, 0)

def draw_circle(z, r):
    t.penup()
    t.goto(z.real, z.imag - r)
    t.pendown()
    t.circle(r)

# Формула Декарта (кривизни можуть бути від’ємні для обвідного кола)
def descartes(c1, k1, c2, k2, c3, k3, sign=1):
    k4 = k1 + k2 + k3 + 2*sign*math.sqrt(k1*k2 + k2*k3 + k3*k1)
    c4 = (k1*c1 + k2*c2 + k3*c3 +
          2*sign*cmath.sqrt(k1*k2*c1*c2 + k2*k3*c2*c3 + k3*k1*c3*c1)) / k4
    return c4, k4

# Правильна перевірка дотику з урахуванням знаків кривизни
def touches_all(c4, k4, triples, eps=1.0):
    r4 = 1/abs(k4)
    for (ci, ki) in triples:
        ri = 1/abs(ki)
        d = abs(c4 - ci)
        # якщо знаки однакові -> зовнішній дотик; інакше -> внутрішній
        expected = ri + r4 if ki * k4 > 0 else abs(ri - r4)
        if abs(d - expected) > eps:
            return False
    return True

def apollonian(c1, k1, c2, k2, c3, k3, depth, drawn, R, r_min=1.0):
    if depth == 0:
        return
    for sign in (1, -1):
        try:
            c4, k4 = descartes(c1, k1, c2, k2, c3, k3, sign)
        except ValueError:
            continue

        r4 = 1/abs(k4)

        # фільтри
        if r4 < r_min:                # занадто маленькі — стоп
            continue
        if abs(c4) + r4 > R + 1.0:    # за межами великого кола
            continue
        # уникаємо повторного отримання вже відомих кіл
        key = (round(c4.real, 3), round(c4.imag, 3), round(r4, 3))
        if key in drawn:
            continue
        # перевірка дотику до всіх трьох вихідних кіл
        if not touches_all(c4, k4, [(c1, k1), (c2, k2), (c3, k3)]):
            continue

        drawn.add(key)
        draw_circle(c4, r4)

        # Рекурсія для трьох нових трійок
        apollonian(c4, k4, c1, k1, c2, k2, depth-1, drawn, R, r_min)
        apollonian(c4, k4, c2, k2, c3, k3, depth-1, drawn, R, r_min)
        apollonian(c4, k4, c3, k3, c1, k1, depth-1, drawn, R, r_min)

# === Старт ===
R = 200
c_big, k_big = 0+0j, -1/R                  # обвідне коло: від’ємна кривизна
c1, k1 = -R/2+0j, 1/(R/2)
c2, k2 =  R/2+0j, 1/(R/2)

draw_circle(c_big, R)
draw_circle(c1, 1/k1)
draw_circle(c2, 1/k2)

drawn = set()

# Знаходимо перше внутрішнє коло між трьома стартовими
for sign in (1, -1):
    c3, k3 = descartes(c_big, k_big, c1, k1, c2, k2, sign)
    r3 = 1/abs(k3)
    if r3 < R/2:               # внутрішнє
        draw_circle(c3, r3)
        drawn.add((round(c3.real, 3), round(c3.imag, 3), round(r3, 3)))
        # запускаємо рекурсію від усіх трьох трійок
        apollonian(c3, k3, c_big, k_big, c1, k1, depth=7, drawn=drawn, R=R, r_min=0.8)
        apollonian(c3, k3, c_big, k_big, c2, k2, depth=7, drawn=drawn, R=R, r_min=0.8)
        apollonian(c3, k3, c1, k1, c2, k2, depth=7, drawn=drawn, R=R, r_min=0.8)

turtle.update()
turtle.done()
