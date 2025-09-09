import turtle, math, cmath

# === Налаштування ===
t = turtle.Turtle()
t.hideturtle()
t.speed(0)
turtle.tracer(0, 0)

# Малювання кола
def draw_circle(z, r):
    t.penup()
    t.goto(z.real, z.imag - r)
    t.pendown()
    t.circle(r)

# Формула Декарта (комплексна)
def descartes(c1, k1, c2, k2, c3, k3, sign=1):
    k4 = k1 + k2 + k3 + 2*sign*math.sqrt(k1*k2 + k2*k3 + k3*k1)
    c4 = (k1*c1 + k2*c2 + k3*c3 +
          2*sign*cmath.sqrt(k1*k2*c1*c2 + k2*k3*c2*c3 + k3*k1*c3*c1)) / k4
    return c4, k4

# Рекурсія з фільтрами
def apollonian(c1, k1, c2, k2, c3, k3, depth, drawn, R, r_min=1.0, eps=1e-2):
    if depth == 0:
        return
    for sign in [1, -1]:
        try:
            c4, k4 = descartes(c1, k1, c2, k2, c3, k3, sign)
        except ValueError:
            continue
        r4 = 1/abs(k4)

        # --- фільтр від дуже малих кіл ---
        if r4 < r_min:
            continue

        # --- фільтр від зовнішнього кола ---
        if abs(r4 - R) < eps:
            continue

        # --- фільтр від кіл за межами ---
        if abs(c4) + r4 > R + eps:
            continue

        # --- фільтр від дублювань ---
        key = (round(c4.real, 3), round(c4.imag, 3), round(r4, 3))
        if key in drawn:
            continue
        drawn.add(key)

        draw_circle(c4, r4)

        # рекурсивно малюємо далі
        apollonian(c4, k4, c1, k1, c2, k2, depth-1, drawn, R, r_min, eps)
        apollonian(c4, k4, c2, k2, c3, k3, depth-1, drawn, R, r_min, eps)
        apollonian(c4, k4, c3, k3, c1, k1, depth-1, drawn, R, r_min, eps)

# === Стартова конфігурація ===
R = 200
c_big, k_big = 0+0j, -1/R
c1, k1 = -R/2+0j, 1/(R/2)
c2, k2 =  R/2+0j, 1/(R/2)

draw_circle(c_big, R)
draw_circle(c1, 1/k1)
draw_circle(c2, 1/k2)

drawn = set()
apollonian(c_big, k_big, c1, k1, c2, k2, depth=6, drawn=drawn, R=R, r_min=1.0)

turtle.update()
turtle.done()
