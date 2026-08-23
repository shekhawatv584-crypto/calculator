from tkinter import *
import math
from datetime import datetime, date, timedelta


# =========================================================
# GLOBAL VARIABLES
# =========================================================

expr = ""
history = []
memory = 0.0
ans = ""


# =========================================================
# CALCULATOR FUNCTIONS
# =========================================================

def press(key):
    global expr
    expr += str(key)
    display.set(expr)


def keyboard_input(event):
    if event.keysym == "Return":
        equal()
    elif event.keysym == "BackSpace":
        backspace()
    elif event.keysym == "Escape":
        clear()
    elif event.char in "0123456789+-*/().":
        press(event.char)
    elif event.char == "%":
        percentage()
    elif event.char == "^":
        power()


def safe_eval(s):
    return eval(s, {"__builtins__": {}}, {})


def equal():
    global expr, ans

    try:
        if not expr:
            return

        calculation = expr
        result = safe_eval(expr)

        if isinstance(result, float) and result.is_integer():
            result = int(result)

        result = str(result)
        ans = result

        history.append(f"{calculation} = {result}")
        update_history()

        expression_display.set(calculation)
        display.set(result)

        expr = result

    except ZeroDivisionError:
        display.set("Cannot divide by 0")
        expr = ""

    except Exception:
        display.set("Invalid expression")
        expr = ""


def answer():
    global expr

    if ans:
        expr += str(ans)
        display.set(expr)


def clear():
    global expr

    expr = ""
    display.set("")
    expression_display.set("")


def backspace():
    global expr

    expr = expr[:-1]
    display.set(expr)


def percentage():
    global expr

    try:
        if expr:
            result = float(safe_eval(expr)) / 100
            expr = clean_number(result)
            display.set(expr)

    except Exception:
        display.set("Error")
        expr = ""


def plus_minus():
    global expr

    if expr:
        if expr.startswith("-"):
            expr = expr[1:]
        else:
            expr = "-" + expr

        display.set(expr)


def square_root():
    global expr

    try:
        result = math.sqrt(float(safe_eval(expr)))
        expr = clean_number(result)
        display.set(expr)

    except Exception:
        display.set("Error")
        expr = ""


def square():
    global expr

    try:
        result = float(safe_eval(expr)) ** 2
        expr = clean_number(result)
        display.set(expr)

    except Exception:
        display.set("Error")
        expr = ""


def power():
    global expr

    if expr:
        expr += "**"
        display.set(expr)


def pi_value():
    global expr

    expr += str(math.pi)
    display.set(expr)


def sin_value():
    apply_trig(math.sin)


def cos_value():
    apply_trig(math.cos)


def tan_value():
    apply_trig(math.tan)


def apply_trig(fn):
    global expr

    try:
        value = float(safe_eval(expr))
        result = fn(math.radians(value))

        if abs(result) < 1e-10:
            result = 0

        expr = clean_number(result)
        display.set(expr)

    except Exception:
        display.set("Error")
        expr = ""


def factorial_value():
    global expr

    try:
        value = int(safe_eval(expr))

        if value < 0:
            raise ValueError

        expr = str(math.factorial(value))
        display.set(expr)

    except Exception:
        display.set("Error")
        expr = ""


def clean_number(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(round(value, 12))


# =========================================================
# HISTORY
# =========================================================

def update_history():
    history_box.delete(0, END)

    for item in history:
        history_box.insert(END, item)


def clear_history():
    history.clear()
    history_box.delete(0, END)


def history_select(event=None):
    global expr

    try:
        selected = history_box.curselection()

        if selected:
            item = history_box.get(selected[0])
            result = item.rsplit("=", 1)[-1].strip()

            expr = result
            display.set(expr)

    except Exception:
        pass


# =========================================================
# MEMORY
# =========================================================

def memory_clear():
    global memory

    memory = 0
    memory_indicator.set("")


def memory_recall():
    global expr

    if memory != 0:
        expr = clean_number(memory)
        display.set(expr)


def memory_add():
    global memory

    try:
        memory += float(safe_eval(expr))
        memory_indicator.set("M")

    except Exception:
        pass


def memory_subtract():
    global memory

    try:
        memory -= float(safe_eval(expr))
        memory_indicator.set("M")

    except Exception:
        pass


# =========================================================
# VIEW SYSTEM
# =========================================================

views = {}


def clear_content():
    for frame in views.values():
        frame.pack_forget()


def show_view(name):
    clear_content()

    if name in views:
        views[name].pack(fill=BOTH, expand=True)

    mode_label.config(text=name)

    for key, btn in nav_buttons.items():
        if key == name:
            btn.configure(bg="#555555")
        else:
            btn.configure(bg="#303030")


# =========================================================
# GRAPHING
# =========================================================

graph_ymin = -2.0
graph_ymax = 2.0


def draw_graph():
    canvas.delete("all")

    try:
        expr_text = graph_expr.get().strip()

        if not expr_text:
            return

        xmin = float(graph_xmin.get())
        xmax = float(graph_xmax.get())

        if xmin >= xmax:
            raise ValueError

        w = canvas.winfo_width()
        h = canvas.winfo_height()

        if w < 50 or h < 50:
            return

        def to_screen(x, y):
            sx = (x - xmin) / (xmax - xmin) * w
            sy = h - (
                (y - graph_ymin)
                / (graph_ymax - graph_ymin)
                * h
            )

            return sx, sy

        # Grid
        for i in range(11):
            x = w * i / 10
            y = h * i / 10

            canvas.create_line(
                x, 0, x, h,
                fill="#333333"
            )

            canvas.create_line(
                0, y, w, y,
                fill="#333333"
            )

        # X axis
        if xmin <= 0 <= xmax:
            x0 = (0 - xmin) / (xmax - xmin) * w

            canvas.create_line(
                x0, 0, x0, h,
                fill="#777777",
                width=2
            )

        # Y axis
        if graph_ymin <= 0 <= graph_ymax:
            y0 = h - (
                (0 - graph_ymin)
                / (graph_ymax - graph_ymin)
                * h
            )

            canvas.create_line(
                0, y0, w, y0,
                fill="#777777",
                width=2
            )

        points = []

        for i in range(801):

            x = xmin + (xmax - xmin) * i / 800

            try:

                env = {
                    "x": x,
                    "sin": math.sin,
                    "cos": math.cos,
                    "tan": math.tan,
                    "sqrt": math.sqrt,
                    "log": math.log,
                    "pi": math.pi,
                    "e": math.e,
                    "abs": abs
                }

                y = float(
                    eval(
                        expr_text,
                        {"__builtins__": {}},
                        env
                    )
                )

                if not math.isfinite(y):
                    raise ValueError

                if abs(y) > 1e6:
                    raise ValueError

                sx, sy = to_screen(x, y)

                if 0 <= sy <= h:
                    points.append((sx, sy))
                else:
                    points.append(None)

            except Exception:
                points.append(None)

        last = None

        for point in points:

            if point is None:
                last = None
                continue

            if last is not None:

                canvas.create_line(
                    last[0],
                    last[1],
                    point[0],
                    point[1],
                    fill="#AAAAAA",
                    width=2
                )

            last = point

        graph_status.config(
            text=f"y = {expr_text}    x: {xmin:g} to {xmax:g}"
        )

    except Exception:

        graph_status.config(
            text="Invalid graph expression or range"
        )


def set_graph_range():

    global graph_ymin, graph_ymax

    try:

        graph_ymin = float(graph_ymin_var.get())
        graph_ymax = float(graph_ymax_var.get())

        if graph_ymin >= graph_ymax:
            raise ValueError

        draw_graph()

    except Exception:

        graph_status.config(
            text="Invalid Y range"
        )


# =========================================================
# PROGRAMMER
# =========================================================

def programmer_convert(*args):

    try:

        raw = programmer_input.get().strip()
        base = int(programmer_base.get())

        value = int(raw, base)

        prog_dec.set(str(value))
        prog_bin.set(format(value, "b"))
        prog_oct.set(format(value, "o"))
        prog_hex.set(format(value, "X"))

    except Exception:

        prog_dec.set("Invalid")
        prog_bin.set("Invalid")
        prog_oct.set("Invalid")
        prog_hex.set("Invalid")


# =========================================================
# DATE CALCULATOR
# =========================================================

def parse_date(s):
    return datetime.strptime(
        s.strip(),
        "%d-%m-%Y"
    ).date()


def date_difference():

    try:

        d1 = parse_date(date1_var.get())
        d2 = parse_date(date2_var.get())

        days = abs((d2 - d1).days)

        date_result.set(
            f"{days} days"
        )

    except Exception:

        date_result.set(
            "Use DD-MM-YYYY"
        )


def add_days():

    try:

        d = parse_date(date_add_var.get())
        n = int(days_var.get())

        result = d + timedelta(days=n)

        date_add_result.set(
            result.strftime("%d-%m-%Y")
        )

    except Exception:

        date_add_result.set(
            "Invalid date/days"
        )


# =========================================================
# UNIT CONVERSION DATA
# =========================================================

conversion_data = {

    "Currency": {
        "Indian Rupee (INR)": 1.0,
        "US Dollar (USD)": 83.50,
        "Euro (EUR)": 90.50,
        "British Pound (GBP)": 106.00,
        "Japanese Yen (JPY)": 0.58,
        "UAE Dirham (AED)": 22.75,
    },

    "Volume": {
        "Liter": 1.0,
        "Milliliter": 0.001,
        "Cubic meter": 1000.0,
        "US gallon": 3.785411784,
        "Cup": 0.2365882365,
    },

    "Length": {
        "Meter": 1.0,
        "Kilometer": 1000.0,
        "Centimeter": 0.01,
        "Millimeter": 0.001,
        "Mile": 1609.344,
        "Yard": 0.9144,
        "Foot": 0.3048,
        "Inch": 0.0254,
    },

    "Weight and mass": {
        "Kilogram": 1.0,
        "Gram": 0.001,
        "Milligram": 0.000001,
        "Pound": 0.45359237,
        "Ounce": 0.028349523125,
        "Tonne": 1000.0,
    },

    "Temperature": {
        "Celsius": "temperature",
        "Fahrenheit": "temperature",
        "Kelvin": "temperature",
    },

    "Energy": {
        "Joule": 1.0,
        "Kilojoule": 1000.0,
        "Calorie": 4.184,
        "Kilocalorie": 4184.0,
        "Watt-hour": 3600.0,
        "Kilowatt-hour": 3600000.0,
    },

    "Area": {
        "Square meter": 1.0,
        "Square kilometer": 1000000.0,
        "Square foot": 0.09290304,
        "Square yard": 0.83612736,
        "Acre": 4046.8564224,
        "Hectare": 10000.0,
    },

    "Speed": {
        "Meter/second": 1.0,
        "Kilometer/hour": 1 / 3.6,
        "Mile/hour": 0.44704,
        "Knot": 0.5144444444,
        "Foot/second": 0.3048,
    },

    "Time": {
        "Second": 1.0,
        "Minute": 60.0,
        "Hour": 3600.0,
        "Day": 86400.0,
        "Week": 604800.0,
    },
}


def temp_to_c(v, unit):

    if unit == "Celsius":
        return v

    if unit == "Fahrenheit":
        return (v - 32) * 5 / 9

    return v - 273.15


def c_to_temp(c, unit):

    if unit == "Celsius":
        return c

    if unit == "Fahrenheit":
        return c * 9 / 5 + 32

    return c + 273.15


def convert_units():

    try:

        category = converter_category.get()
        value = float(converter_value.get())

        from_u = converter_from.get()
        to_u = converter_to.get()

        if category == "Temperature":

            c = temp_to_c(
                value,
                from_u
            )

            result = c_to_temp(
                c,
                to_u
            )

        else:

            factors = conversion_data[category]

            result = (
                value * factors[from_u]
            ) / factors[to_u]

        converter_result.set(
            clean_number(result)
        )

    except Exception:

        converter_result.set(
            "Invalid input"
        )


# =========================================================
# MAIN WINDOW
# =========================================================

if __name__ == "__main__":

    root = Tk()

    root.title("Advanced Calculator")

    root.geometry("950x620")
    root.minsize(850, 550)

    # =====================================================
    # BLACK + GRAY THEME ONLY
    # =====================================================

    BG = "#1A1A1A"
    SIDEBAR = "#222222"
    PANEL = "#2A2A2A"

    BUTTON = "#303030"
    BUTTON_HOVER = "#444444"

    TEXT = "#FFFFFF"
    SECONDARY_TEXT = "#AAAAAA"

    OPERATOR = "#3A3A3A"
    EQUAL = "#555555"

    root.configure(bg=BG)

    # =====================================================
    # VARIABLES
    # =====================================================

    display = StringVar()
    expression_display = StringVar()
    memory_indicator = StringVar()

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    root.grid_columnconfigure(1, weight=1)
    root.grid_rowconfigure(0, weight=1)

    sidebar = Frame(
        root,
        bg=SIDEBAR,
        width=190
    )

    sidebar.grid(
        row=0,
        column=0,
        sticky="ns"
    )

    sidebar.grid_propagate(False)

    main = Frame(
        root,
        bg=BG
    )

    main.grid(
        row=0,
        column=1,
        sticky="nsew"
    )

    main.grid_rowconfigure(
        1,
        weight=1
    )

    main.grid_columnconfigure(
        0,
        weight=1
    )

    history_area = Frame(
        root,
        bg=BG,
        width=220
    )

    history_area.grid(
        row=0,
        column=2,
        sticky="ns"
    )

    history_area.grid_propagate(False)

    # =====================================================
    # TOP
    # =====================================================

    top = Frame(
        main,
        bg=BG
    )

    top.grid(
        row=0,
        column=0,
        sticky="ew",
        padx=12,
        pady=(10, 0)
    )

    mode_label = Label(
        top,
        text="Standard",
        bg=BG,
        fg=SECONDARY_TEXT,
        font=("Arial", 12)
    )

    mode_label.pack(
        side=LEFT
    )

    # =====================================================
    # CONTENT
    # =====================================================

    content = Frame(
        main,
        bg=BG
    )

    content.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=12,
        pady=8
    )

    content.grid_rowconfigure(
        0,
        weight=1
    )

    content.grid_columnconfigure(
        0,
        weight=1
    )

    views = {}

    # =====================================================
    # BUTTON CREATOR
    # =====================================================

    def create_button(
        parent,
        text,
        command,
        row,
        column,
        bg=BUTTON,
        fg=TEXT
    ):

        b = Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 11),
            bg=bg,
            fg=fg,
            activebackground=BUTTON_HOVER,
            activeforeground=TEXT,
            bd=0,
            relief="flat"
        )

        b.grid(
            row=row,
            column=column,
            padx=1,
            pady=1,
            sticky="nsew"
        )

        return b

    # =====================================================
    # STANDARD VIEW
    # =====================================================

    standard_frame = Frame(
        content,
        bg=BG
    )

    views["Standard"] = standard_frame

    calc_frame = Frame(
        standard_frame,
        bg=BG
    )

    calc_frame.pack(
        fill=BOTH,
        expand=True
    )

    display_frame = Frame(
        calc_frame,
        bg=BG
    )

    display_frame.pack(
        fill=X,
        padx=10,
        pady=(5, 8)
    )

    Label(
        display_frame,
        textvariable=expression_display,
        bg=BG,
        fg=SECONDARY_TEXT,
        font=("Arial", 15),
        anchor="e"
    ).pack(fill=X)

    Label(
        display_frame,
        textvariable=memory_indicator,
        bg=BG,
        fg=SECONDARY_TEXT,
        font=("Arial", 11),
        anchor="w"
    ).pack(fill=X)

    entry = Entry(
        display_frame,
        textvariable=display,
        font=("Arial", 26, "bold"),
        bg=BG,
        fg=TEXT,
        bd=0,
        justify="right",
        insertbackground=TEXT
    )

    entry.pack(
        fill=X,
        ipady=10
    )

    # =====================================================
    # STANDARD BUTTONS
    # =====================================================

    button_area = Frame(
        calc_frame,
        bg=BG
    )

    button_area.pack(
        fill=BOTH,
        expand=True,
        padx=5
    )

    for c in range(4):
        button_area.grid_columnconfigure(
            c,
            weight=1
        )

    for r in range(6):
        button_area.grid_rowconfigure(
            r,
            weight=1
        )

    buttons = [

        ("MC", memory_clear, 0, 0, OPERATOR),
        ("MR", memory_recall, 0, 1, OPERATOR),
        ("M+", memory_add, 0, 2, OPERATOR),
        ("M-", memory_subtract, 0, 3, OPERATOR),

        ("CE", clear, 1, 0, BUTTON),
        ("C", clear, 1, 1, BUTTON),
        ("⌫", backspace, 1, 2, BUTTON),
        ("÷", lambda: press("/"), 1, 3, OPERATOR),

        ("7", lambda: press(7), 2, 0, BUTTON),
        ("8", lambda: press(8), 2, 1, BUTTON),
        ("9", lambda: press(9), 2, 2, BUTTON),
        ("×", lambda: press("*"), 2, 3, OPERATOR),

        ("4", lambda: press(4), 3, 0, BUTTON),
        ("5", lambda: press(5), 3, 1, BUTTON),
        ("6", lambda: press(6), 3, 2, BUTTON),
        ("−", lambda: press("-"), 3, 3, OPERATOR),

        ("1", lambda: press(1), 4, 0, BUTTON),
        ("2", lambda: press(2), 4, 1, BUTTON),
        ("3", lambda: press(3), 4, 2, BUTTON),
        ("+", lambda: press("+"), 4, 3, OPERATOR),

        ("+/-", plus_minus, 5, 0, BUTTON),
        ("0", lambda: press(0), 5, 1, BUTTON),
        (".", lambda: press("."), 5, 2, BUTTON),
        ("=", equal, 5, 3, EQUAL)
    ]

    for item in buttons:

        create_button(
            button_area,
            item[0],
            item[1],
            item[2],
            item[3],
            item[4]
        )

    # =====================================================
    # SCIENTIFIC VIEW
    # =====================================================

    scientific_frame = Frame(
        content,
        bg=BG
    )

    views["Scientific"] = scientific_frame

    sci_calc_frame = Frame(
        scientific_frame,
        bg=BG
    )

    sci_calc_frame.pack(
        fill=BOTH,
        expand=True
    )

    sci_display_frame = Frame(
        sci_calc_frame,
        bg=BG
    )

    sci_display_frame.pack(
        fill=X,
        padx=10,
        pady=(5, 8)
    )

    Label(
        sci_display_frame,
        textvariable=expression_display,
        bg=BG,
        fg=SECONDARY_TEXT,
        font=("Arial", 15),
        anchor="e"
    ).pack(fill=X)

    Label(
        sci_display_frame,
        textvariable=memory_indicator,
        bg=BG,
        fg=SECONDARY_TEXT,
        font=("Arial", 11),
        anchor="w"
    ).pack(fill=X)

    sci_entry = Entry(
        sci_display_frame,
        textvariable=display,
        font=("Arial", 32, "bold"),
        bg=BG,
        fg=TEXT,
        bd=0,
        justify="right",
        insertbackground=TEXT
    )

    sci_entry.pack(
        fill=X,
        ipady=10
    )

    # =====================================================
    # SCIENTIFIC BUTTONS
    # =====================================================

    sci_grid = Frame(
        sci_calc_frame,
        bg=BG
    )

    sci_grid.pack(
        fill=X,
        padx=5,
        pady=5
    )

    for c in range(4):
        sci_grid.grid_columnconfigure(
            c,
            weight=1
        )

    sci_buttons = [

        ("sin", sin_value, 0, 0),
        ("cos", cos_value, 0, 1),
        ("tan", tan_value, 0, 2),
        ("√", square_root, 0, 3),

        ("x²", square, 1, 0),
        ("xʸ", power, 1, 1),
        ("π", pi_value, 1, 2),
        ("n!", factorial_value, 1, 3),

        ("%", percentage, 2, 0),
        ("(", lambda: press("("), 2, 1),
        (")", lambda: press(")"), 2, 2)
    ]

    for text, cmd, r, c in sci_buttons:

        create_button(
            sci_grid,
            text,
            cmd,
            r,
            c,
            BUTTON
        )

    # =====================================================
    # SCIENTIFIC STANDARD KEYPAD
    # =====================================================

    sci_button_area = Frame(
        sci_calc_frame,
        bg=BG
    )

    sci_button_area.pack(
        fill=BOTH,
        expand=True,
        padx=5
    )

    for c in range(4):
        sci_button_area.grid_columnconfigure(
            c,
            weight=1
        )

    for r in range(6):
        sci_button_area.grid_rowconfigure(
            r,
            weight=1
        )

    for item in buttons:

        create_button(
            sci_button_area,
            item[0],
            item[1],
            item[2],
            item[3],
            item[4]
        )

    # =====================================================
    # GRAPHING
    # =====================================================

    graph_frame = Frame(
        content,
        bg=BG
    )

    views["Graphing"] = graph_frame

    graph_top = Frame(
        graph_frame,
        bg=BG
    )

    graph_top.pack(
        fill=X,
        pady=8
    )

    Label(
        graph_top,
        text="y =",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    graph_expr = StringVar(
        value="sin(x)"
    )

    Entry(
        graph_top,
        textvariable=graph_expr,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT
    ).pack(
        side=LEFT,
        fill=X,
        expand=True,
        padx=6
    )

    Button(
        graph_top,
        text="Plot",
        command=draw_graph,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        bd=0,
        padx=18
    ).pack(side=LEFT)

    range_frame = Frame(
        graph_frame,
        bg=BG
    )

    range_frame.pack(
        fill=X
    )

    graph_xmin = StringVar(
        value="-10"
    )

    graph_xmax = StringVar(
        value="10"
    )

    graph_ymin_var = StringVar(
        value="-2"
    )

    graph_ymax_var = StringVar(
        value="2"
    )

    for label, var in [

        ("X min", graph_xmin),
        ("X max", graph_xmax),
        ("Y min", graph_ymin_var),
        ("Y max", graph_ymax_var)

    ]:

        Label(
            range_frame,
            text=label,
            bg=BG,
            fg=SECONDARY_TEXT
        ).pack(side=LEFT)

        Entry(
            range_frame,
            textvariable=var,
            width=8,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT
        ).pack(
            side=LEFT,
            padx=4
        )

    Button(
        range_frame,
        text="Apply",
        command=set_graph_range,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        bd=0
    ).pack(
        side=LEFT,
        padx=6
    )

    canvas = Canvas(
        graph_frame,
        bg="#111111",
        highlightthickness=0
    )

    canvas.pack(
        fill=BOTH,
        expand=True,
        pady=10
    )

    graph_status = Label(
        graph_frame,
        text="Try sin(x), cos(x), x*x or sqrt(abs(x))",
        bg=BG,
        fg=SECONDARY_TEXT
    )

    graph_status.pack(
        anchor="w"
    )

    # =====================================================
    # PROGRAMMER
    # =====================================================

    programmer_frame = Frame(
        content,
        bg=BG
    )

    views["Programmer"] = programmer_frame

    Label(
        programmer_frame,
        text="Programmer Calculator",
        bg=BG,
        fg=TEXT,
        font=("Arial", 18, "bold")
    ).pack(
        anchor="w",
        pady=10
    )

    prog_input_frame = Frame(
        programmer_frame,
        bg=BG
    )

    prog_input_frame.pack(
        fill=X,
        pady=5
    )

    programmer_input = StringVar(
        value="255"
    )

    programmer_base = StringVar(
        value="10"
    )

    Label(
        prog_input_frame,
        text="Input:",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    Entry(
        prog_input_frame,
        textvariable=programmer_input,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT,
        width=25
    ).pack(
        side=LEFT,
        padx=6
    )

    OptionMenu(
        prog_input_frame,
        programmer_base,
        "2",
        "8",
        "10",
        "16",
        command=programmer_convert
    ).pack(side=LEFT)

    Button(
        prog_input_frame,
        text="Convert",
        command=programmer_convert,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        bd=0,
        padx=15
    ).pack(
        side=LEFT,
        padx=6
    )

    prog_dec = StringVar()
    prog_bin = StringVar()
    prog_oct = StringVar()
    prog_hex = StringVar()

    for label, var in [

        ("Decimal", prog_dec),
        ("Binary", prog_bin),
        ("Octal", prog_oct),
        ("Hexadecimal", prog_hex)

    ]:

        row = Frame(
            programmer_frame,
            bg=BG
        )

        row.pack(
            fill=X,
            pady=5
        )

        Label(
            row,
            text=label,
            width=15,
            anchor="w",
            bg=BG,
            fg=SECONDARY_TEXT
        ).pack(side=LEFT)

        Entry(
            row,
            textvariable=var,
            bg=PANEL,
            fg=TEXT,
            state="readonly",
            readonlybackground=PANEL
        ).pack(
            side=LEFT,
            fill=X,
            expand=True
        )

    programmer_input.trace_add(
        "write",
        lambda *args: programmer_convert()
    )

    programmer_convert()

    # =====================================================
    # DATE CALCULATOR
    # =====================================================

    date_frame = Frame(
        content,
        bg=BG
    )

    views["Date calculation"] = date_frame

    Label(
        date_frame,
        text="Date Calculation",
        bg=BG,
        fg=TEXT,
        font=("Arial", 18, "bold")
    ).pack(
        anchor="w",
        pady=10
    )

    drow = Frame(
        date_frame,
        bg=BG
    )

    drow.pack(
        fill=X,
        pady=8
    )

    date1_var = StringVar(
        value=date.today().strftime("%d-%m-%Y")
    )

    date2_var = StringVar(
        value=date.today().strftime("%d-%m-%Y")
    )

    Label(
        drow,
        text="Date 1 (DD-MM-YYYY)",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    Entry(
        drow,
        textvariable=date1_var,
        width=15,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT
    ).pack(
        side=LEFT,
        padx=5
    )

    Label(
        drow,
        text="Date 2",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    Entry(
        drow,
        textvariable=date2_var,
        width=15,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT
    ).pack(
        side=LEFT,
        padx=5
    )

    Button(
        drow,
        text="Difference",
        command=date_difference,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        bd=0
    ).pack(
        side=LEFT,
        padx=5
    )

    date_result = StringVar()

    Label(
        date_frame,
        textvariable=date_result,
        bg=BG,
        fg=TEXT,
        font=("Arial", 14)
    ).pack(
        anchor="w"
    )

    arow = Frame(
        date_frame,
        bg=BG
    )

    arow.pack(
        fill=X,
        pady=18
    )

    date_add_var = StringVar(
        value=date.today().strftime("%d-%m-%Y")
    )

    days_var = StringVar(
        value="30"
    )

    Label(
        arow,
        text="Date",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    Entry(
        arow,
        textvariable=date_add_var,
        width=15,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT
    ).pack(
        side=LEFT,
        padx=5
    )

    Label(
        arow,
        text="Days (+/-)",
        bg=BG,
        fg=TEXT
    ).pack(side=LEFT)

    Entry(
        arow,
        textvariable=days_var,
        width=10,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT
    ).pack(
        side=LEFT,
        padx=5
    )

    Button(
        arow,
        text="Add / Subtract",
        command=add_days,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        bd=0
    ).pack(
        side=LEFT,
        padx=5
    )

    date_add_result = StringVar()

    Label(
        date_frame,
        textvariable=date_add_result,
        bg=BG,
        fg=TEXT,
        font=("Arial", 14)
    ).pack(
        anchor="w"
    )

    # =====================================================
    # CONVERTER VARIABLES
    # =====================================================

    converter_category = StringVar()
    converter_value = StringVar(value="1")
    converter_from = StringVar()
    converter_to = StringVar()
    converter_result = StringVar()

    # =====================================================
    # CONVERTER BUILDER
    # =====================================================

    def build_converter(category):

        frame = Frame(
            content,
            bg=BG
        )

        views[category] = frame

        Label(
            frame,
            text=f"{category} Converter",
            bg=BG,
            fg=TEXT,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w",
            pady=10
        )

        row = Frame(
            frame,
            bg=BG
        )

        row.pack(
            fill=X,
            pady=10
        )

        Label(
            row,
            text="Value",
            bg=BG,
            fg=TEXT
        ).pack(side=LEFT)

        Entry(
            row,
            textvariable=converter_value,
            width=15,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT
        ).pack(
            side=LEFT,
            padx=6
        )

        Label(
            frame,
            text="From",
            bg=BG,
            fg=SECONDARY_TEXT
        ).pack(
            anchor="w"
        )

        from_box = OptionMenu(
            frame,
            converter_from,
            ""
        )

        from_box.configure(
            bg=PANEL,
            fg=TEXT,
            activebackground=BUTTON_HOVER,
            activeforeground=TEXT,
            bd=0,
            width=25
        )

        from_box["menu"].configure(
            bg=PANEL,
            fg=TEXT
        )

        from_box.pack(
            anchor="w",
            pady=3
        )

        Label(
            frame,
            text="To",
            bg=BG,
            fg=SECONDARY_TEXT
        ).pack(
            anchor="w"
        )

        to_box = OptionMenu(
            frame,
            converter_to,
            ""
        )

        to_box.configure(
            bg=PANEL,
            fg=TEXT,
            activebackground=BUTTON_HOVER,
            activeforeground=TEXT,
            bd=0,
            width=25
        )

        to_box["menu"].configure(
            bg=PANEL,
            fg=TEXT
        )

        to_box.pack(
            anchor="w",
            pady=3
        )

        Button(
            frame,
            text="Convert",
            command=convert_units,
            bg=BUTTON,
            fg=TEXT,
            activebackground=BUTTON_HOVER,
            bd=0,
            padx=25,
            pady=7
        ).pack(
            anchor="w",
            pady=10
        )

        Label(
            frame,
            text="Result",
            bg=BG,
            fg=SECONDARY_TEXT
        ).pack(
            anchor="w"
        )

        Label(
            frame,
            textvariable=converter_result,
            bg=BG,
            fg=TEXT,
            font=("Arial", 20, "bold")
        ).pack(
            anchor="w",
            pady=5
        )

        units = list(
            conversion_data[category].keys()
        )

        from_box["menu"].delete(
            0,
            "end"
        )

        to_box["menu"].delete(
            0,
            "end"
        )

        for u in units:

            from_box["menu"].add_command(
                label=u,
                command=lambda v=u: converter_from.set(v)
            )

            to_box["menu"].add_command(
                label=u,
                command=lambda v=u: converter_to.set(v)
            )

        converter_from.set(
            units[0]
        )

        converter_to.set(
            units[1]
            if len(units) > 1
            else units[0]
        )

    for category in conversion_data:
        build_converter(category)

    # =====================================================
    # SIDEBAR
    # =====================================================

    Label(
        sidebar,
        text="CALCULATOR",
        font=("Arial", 11, "bold"),
        bg=SIDEBAR,
        fg=SECONDARY_TEXT
    ).pack(
        anchor="w",
        padx=15,
        pady=(12, 5)
    )

    nav_buttons = {}

    def nav_button(text, command):

        b = Button(
            sidebar,
            text=text,
            command=command,
            anchor="w",
            font=("Arial", 11),
            bg=BUTTON,
            fg=TEXT,
            activebackground=BUTTON_HOVER,
            activeforeground=TEXT,
            bd=0,
            relief="flat",
            padx=15,
            pady=8
        )

        b.pack(
            fill=X,
            padx=5,
            pady=1
        )

        nav_buttons[text] = b

        return b

    nav_button(
        "Standard",
        lambda: show_view("Standard")
    )

    nav_button(
        "Scientific",
        lambda: show_view("Scientific")
    )

    Label(
        sidebar,
        text="TOOLS",
        font=("Arial", 11, "bold"),
        bg=SIDEBAR,
        fg=SECONDARY_TEXT
    ).pack(
        anchor="w",
        padx=15,
        pady=(15, 5)
    )

    nav_button(
        "Graphing",
        lambda: show_view("Graphing")
    )

    nav_button(
        "Programmer",
        lambda: show_view("Programmer")
    )

    nav_button(
        "Date calculation",
        lambda: show_view("Date calculation")
    )

    Label(
        sidebar,
        text="CONVERTER",
        font=("Arial", 11, "bold"),
        bg=SIDEBAR,
        fg=SECONDARY_TEXT
    ).pack(
        anchor="w",
        padx=15,
        pady=(15, 5)
    )

    for category in conversion_data:

        nav_button(
            category,
            lambda c=category: (
                converter_category.set(c),
                show_view(c)
            )
        )

    # =====================================================
    # HISTORY
    # =====================================================

    Label(
        history_area,
        text="History",
        font=("Arial", 12, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(
        anchor="w",
        padx=15,
        pady=(15, 8)
    )

    history_box = Listbox(
        history_area,
        bg=PANEL,
        fg=TEXT,
        selectbackground="#555555",
        selectforeground=TEXT,
        bd=0,
        font=("Arial", 10)
    )

    history_box.pack(
        fill=BOTH,
        expand=True,
        padx=10,
        pady=5
    )

    history_box.bind(
        "<<ListboxSelect>>",
        history_select
    )

    Button(
        history_area,
        text="Clear history",
        command=clear_history,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        activeforeground=TEXT,
        bd=0,
        relief="flat",
        pady=8
    ).pack(
        fill=X,
        padx=10,
        pady=10
    )

    # =====================================================
    # KEYBOARD
    # =====================================================

    root.bind(
        "<Key>",
        keyboard_input
    )

    entry.focus_set()

    # =====================================================
    # START
    # =====================================================

    show_view("Standard")

    root.mainloop()