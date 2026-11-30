# -*- coding: utf-8 -*-
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt


class AnalizadorVigas:
    def __init__(self):
        self.x = sp.Symbol("x")
        # Geometría y propiedades
        self.L = 0.0
        self.E = 0.0
        self.I = 0.0
        self.tipo_apoyos = ""
        self.apoyos = []

        # Cargas almacenadas
        self.cargas_puntuales = []  # Lista de (magnitud_N, posicion_m)
        self.momentos = []  # Lista de (magnitud_Nm, posicion_m)
        self.cargas_distribuidas = []  # Lista de (funcion_simbolica, inicio_m, fin_m)

        # Funciones matemáticas de la viga
        self.w_x = 0  # Carga transversal
        self.V_x = 0  # Cortante
        self.M_x = 0  # Momento flector
        self.theta_x = 0  # Pendiente
        self.y_x = 0  # Deflexión

        # Unidades
        self.u_long = ""
        self.u_fuerza = ""
        self.u_momento = ""
        self.u_E = ""

    def solicitar_geometria(self):
        """Solicita L, apoyos y propiedades de la sección (E, I)"""

        print("\nSeleccione el sistema de unidades:")
        print(" 1. Sistema Internacional (SI)")
        print(" 2. Sistema Inglés")
        while True:
            sis = input("Opción (1 o 2): ").strip()
            if sis == "1":
                self.u_long = "m"
                self.u_fuerza = "N"
                self.u_momento = "N·m"
                self.u_E = "GPa"
                break
            elif sis == "2":
                self.u_long = "pulg"
                self.u_fuerza = "lb"
                self.u_momento = "lb·pulg"
                self.u_E = "Mpsi"
                break
            print("Entrada no reconocida.")

        while True:
            try:
                self.L = float(
                    input(f"Ingrese la longitud de la viga (L) en {self.u_long}: ")
                )
                if self.L <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Error: Ingrese un número positivo válido.")

        print("\nSeleccione una configuración para la viga:")
        print(" 1. Empotrada en un extremo (Cantilever)")
        print(" 2. Simplemente apoyada (2 apoyos)")

        while True:
            tipo = input("Ingrese el número de la configuración (1 o 2): ").strip()
            if tipo == "1":
                self.tipo_apoyos = "empotrada"
                break
            elif tipo == "2":
                self.tipo_apoyos = "apoyada"
                break
            print("Entrada no reconocida.")

        if self.tipo_apoyos == "empotrada":
            print("\nSeleccione la ubicación del empotramiento:")
            print(" 1. Izquierda (x = 0)")
            print(" 2. Derecha (x = L)")
            while True:
                lado = input(
                    "Ingrese el número de la ubicación del empotramiento (1 o 2): "
                ).strip()
                if lado == "1":
                    self.apoyos = [0.0]  # x = 0
                    break
                elif lado == "2":
                    self.apoyos = [self.L]  # x = L
                    break
                print("Lado no reconocido.")
        else:  # apoyada
            while True:
                try:
                    ap1 = float(
                        input(
                            f"\nUbicación del primer apoyo ({self.u_long} desde la izquierda): "
                        )
                    )
                    ap2 = float(
                        input(
                            f"Ubicación del segundo apoyo ({self.u_long} desde la izquierda): "
                        )
                    )
                    if 0 <= ap1 <= self.L and 0 <= ap2 <= self.L and ap1 != ap2:
                        self.apoyos = sorted([ap1, ap2])  # Ordenamos para facilitar uso
                        break
                    print(
                        f"Error: Las ubicaciones deben estar entre 0 y L ({self.L}) y ser distintas."
                    )
                except:
                    print("Error: Entrada numérica no válida.")

        print("\n-- Seleccione una geometría para la viga --")
        print(" 1. Rectangular")
        print(" 2. Circular")
        print(" 3. Viga en I")
        while True:
            geom = input("Ingrese el número de la geometría (1, 2 o 3): ").strip()
            try:
                if geom == "1":
                    h = float(input(f"Altura de la viga ({self.u_long}): "))
                    b = float(input(f"Ancho de la viga ({self.u_long}): "))
                    self.I = (b * h**3) / 12
                    break
                elif geom == "2":
                    r = float(input(f"Radio de la viga ({self.u_long}): "))
                    self.I = (np.pi * r**4) / 4
                    break
                elif geom == "3":
                    h = float(input(f"Altura total ({self.u_long}): "))
                    b = float(input(f"Ancho de las alas ({self.u_long}): "))
                    tw = float(input(f"Ancho del alma ({self.u_long}): "))
                    tf = float(input(f"Altura (grosor) de cada ala ({self.u_long}): "))
                    h_hueco = h - 2 * tf
                    b_hueco = (b - tw) / 2
                    self.I = (b * h**3) / 12 - 2 * (b_hueco * h_hueco**3) / 12
                    break
                else:
                    print("Geometría no reconocida.")
            except ValueError:
                print("Error de cálculo métrico, inténtalo de nuevo.")

        print("\n-- Ingreso del módulo de elasticidad de la viga --")
        print("Sugerencias:")
        if self.u_E == "GPa":
            print(" - Acero: 200")
            print(" - Aluminio: 70")
        else:
            print(" - Acero: 29")
            print(" - Aluminio: 10")
        while True:
            try:
                e_input = float(input(f"Ingrese el módulo E en {self.u_E}: "))
                if self.u_E == "GPa":
                    self.E = e_input * 1e9  # Convertir a Pascales (N/m2)
                elif self.u_E == "Mpsi":
                    self.E = e_input * 1e6  # Convertir a psi (lb/pulg2)
                # usaremos E en sus correspondientes unidades
                self.EI_Nm2 = self.E * self.I
                break
            except:
                print("Valor no válido.")

    def solicitar_cargas(self):
        """Solicita las cargas puntuales, momentos y distribuidas"""

        print(
            "\n"
            + "CONVENCIÓN: Fuerza hacia abajo = negativa. Momento antihorario = positivo."
            + "\n"
        )

        # Cargas puntuales
        while True:
            try:
                cp = int(input("\nCantidad de cargas puntuales: "))
                for i in range(cp):
                    print(f" -- Carga Puntual {i+1} --")
                    P = float(
                        input(
                            f" Magnitud P ({self.u_fuerza}, Ej: -10 para carga hacia abajo): "
                        )
                    )
                    x_pos = float(input(f" Ubicación x ({self.u_long}): "))
                    if 0 <= x_pos <= self.L:
                        self.cargas_puntuales.append((P, x_pos))
                    else:
                        print(
                            "La posición debe estar dentro de la viga. No se tomará en cuenta esta carga"
                        )
                break
            except:
                print("Entrada no válida.")

        # Momentos puntuales
        while True:
            try:
                cm = int(input("\nCantidad de momentos aplicados directamente: "))
                for i in range(cm):
                    print(f" -- Momento {i+1} --")
                    M = float(input(f" Magnitud ({self.u_momento}): "))
                    x_pos = float(input(f" Ubicación x ({self.u_long}): "))
                    if 0 <= x_pos <= self.L:
                        self.momentos.append((M, x_pos))
                    else:
                        print(
                            "La posición debe estar dentro de la viga. No se tomará en cuenta este momento."
                        )
                break
            except:
                print("Entrada no válida.")

        # Cargas Distribuidas
        while True:
            try:
                cd = int(input("\nCantidad de cargas distribuidas: "))
                for i in range(cd):
                    print(f" -- Carga Distribuida {i+1} --")
                    print(" Tipo de Carga:")
                    print("  1. Uniforme (Constante)")
                    print("  2. Funcional (Ecuación)")
                    tipo = input(" Ingrese el número del tipo (1 o 2): ").strip()
                    x_i = float(input(f" Inicio en x ({self.u_long}): "))
                    x_f = float(input(f" Fin en x ({self.u_long}): "))

                    if not (0 <= x_i < x_f <= self.L):
                        print(
                            " Rango inválido (debe cumplir 0 <= x_i < x_f <= L). Carga descartada."
                        )
                        continue

                    if tipo == "1":
                        mag = float(
                            input(
                                f" Intensidad en y ({self.u_fuerza}/{self.u_long}, Ej: -5 para bajar): "
                            )
                        )
                        expr = sp.sympify(mag)
                    elif tipo == "2":
                        expr_str = input(
                            f' Función q(x) en {self.u_fuerza}/{self.u_long} (ej. "-3*x**2", "-10*sin(x)"): '
                        )
                        expr = sp.sympify(expr_str)
                    else:
                        print(" Entrada no reconocida. Carga descartada.")
                        continue

                    self.cargas_distribuidas.append((expr, x_i, x_f))
                break
            except Exception as e:
                print(f"Entrada no válida: {e}")

    def calcular_estatica(self):
        """Resuelve el sistema estático de la viga"""
        print("Calculando reacciones...")

        S_Fy = 0.0
        S_M0 = 0.0

        # Fuerzas Puntuales
        for P, pos in self.cargas_puntuales:
            S_Fy += P
            S_M0 += P * pos

        # Momentos Puros
        for M, pos in self.momentos:
            S_M0 += M

        # Cargas Distribuidas
        for expr, xi, xf in self.cargas_distribuidas:
            P_eq = sp.integrate(expr, (self.x, xi, xf))
            S_Fy += float(P_eq)
            M_eq = sp.integrate(self.x * expr, (self.x, xi, xf))
            S_M0 += float(M_eq)

        print("Cargas externas netas:")
        print(f" Σ Fy  = {S_Fy:.2f} {self.u_fuerza}")
        print(f" Σ M_0 = {S_M0:.2f} {self.u_momento}")

        if self.tipo_apoyos == "empotrada":
            x_emp = self.apoyos[0]
            Ry = sp.Symbol("Ry")
            M_emp = sp.Symbol("M_emp")

            eq_fy = sp.Eq(S_Fy + Ry, 0)
            eq_m = sp.Eq(S_M0 + M_emp + Ry * x_emp, 0)

            sol = sp.solve((eq_fy, eq_m), (Ry, M_emp))
            self.R1 = float(sol[Ry])
            self.M_empotramiento = float(sol[M_emp])

            print(f"\nReacciones en empotramiento (x={x_emp} {self.u_long}):")
            print(f" Fuerza en Y = {self.R1:.2f} {self.u_fuerza}")
            print(f" Momento = {self.M_empotramiento:.2f} {self.u_momento}")

        else:  # apoyada
            x1, x2 = self.apoyos
            R1 = sp.Symbol("R1")
            R2 = sp.Symbol("R2")

            eq_fy = sp.Eq(S_Fy + R1 + R2, 0)
            eq_m = sp.Eq(S_M0 + R1 * x1 + R2 * x2, 0)

            sol = sp.solve((eq_fy, eq_m), (R1, R2))
            self.R1 = float(sol[R1])
            self.R2 = float(sol[R2])

            print(f"\nReacciones en apoyos simples:")
            print(f" R1 (x={x1} {self.u_long}) = {self.R1:.2f} {self.u_fuerza}")
            print(f" R2 (x={x2} {self.u_long}) = {self.R2:.2f} {self.u_fuerza}")

    def generar_ecuaciones(self):
        """Construye las funciones usando la convención de funciones de singularidad de Sympy y calcula la resistencia."""
        print("Calculando ecuaciones de Bernoulli")

        self.q_x = 0

        for P, pos in self.cargas_puntuales:
            self.q_x += P * sp.SingularityFunction(self.x, pos, -1)

        for expr, xi, xf in self.cargas_distribuidas:
            self.q_x += sp.Piecewise((expr, (self.x >= xi) & (self.x <= xf)), (0, True))

        if self.tipo_apoyos == "empotrada":
            self.q_x += self.R1 * sp.SingularityFunction(self.x, self.apoyos[0], -1)
            self.q_x -= self.M_empotramiento * sp.SingularityFunction(
                self.x, self.apoyos[0], -2
            )
        else:
            self.q_x += self.R1 * sp.SingularityFunction(self.x, self.apoyos[0], -1)
            self.q_x += self.R2 * sp.SingularityFunction(self.x, self.apoyos[1], -1)

        for M, pos in self.momentos:
            self.q_x -= M * sp.SingularityFunction(self.x, pos, -2)

        print("Integrando función de carga neta para obtener Cortante (V)...")
        self.V_x = sp.integrate(self.q_x, self.x)

        print("Integrando Cortante para obtener Momento Flector (M)...")
        self.M_x = sp.integrate(self.V_x, self.x)

        print("Realizando la doble integración para Resistencia de Materiales...")
        theta_eq = sp.integrate(self.M_x, self.x)
        y_eq = sp.integrate(theta_eq, self.x)

        C1, C2 = sp.symbols("C1 C2")
        theta_full = (theta_eq + C1) / self.EI_Nm2
        y_full = (y_eq + C1 * self.x + C2) / self.EI_Nm2

        # Aplicamos las ecuaciones de frontera
        if self.tipo_apoyos == "empotrada":
            x_emp = self.apoyos[0]
            # epsilon es un valor muy pequeño que se usa para evitar la evaluación en la singularidad exacta
            epsilon = 1e-9 if x_emp == 0 else -1e-9
            t_val = theta_full.subs(self.x, x_emp + epsilon)
            y_val = y_full.subs(self.x, x_emp + epsilon)
            sol = sp.solve((t_val, y_val), (C1, C2))
        else:
            x1, x2 = self.apoyos
            eps1 = 1e-9 if x1 == 0 else -1e-9
            eps2 = -1e-9 if x2 == self.L else 1e-9
            y1_val = y_full.subs(self.x, x1 + eps1)
            y2_val = y_full.subs(self.x, x2 + eps2)
            sol = sp.solve((y1_val, y2_val), (C1, C2))

        self.theta_x = theta_full.subs(sol)
        self.y_x = y_full.subs(sol)

    def graficar(self):
        """Grafica los cuatro diagramas: Cortante, Momento, Pendiente y Deflexión"""
        print("Generando graficas (esto puede tomar unos segundos)...")

        # Vector de puntos a evaluar
        x_vals = np.linspace(0.0, self.L, 500)

        # Conversión de ecuaciones simbólicas de SymPy a funciones numéricas de NumPy.
        V_num = sp.lambdify(self.x, self.V_x.rewrite(sp.Piecewise), "numpy")
        M_num = sp.lambdify(self.x, self.M_x.rewrite(sp.Piecewise), "numpy")
        theta_num = sp.lambdify(self.x, self.theta_x.rewrite(sp.Piecewise), "numpy")
        y_num = sp.lambdify(self.x, self.y_x.rewrite(sp.Piecewise), "numpy")

        try:
            # Se calculan los valores de y para todos los x_vals
            V_y = V_num(x_vals)
            M_y = M_num(x_vals)
            t_y = theta_num(x_vals)
            y_y = y_num(x_vals)

            # En caso de que NumPy devuelva un escalar, vectorizar el resultado (ej. Cortante constante).
            if isinstance(V_y, (int, float)):
                V_y = np.full_like(x_vals, V_y)
            if isinstance(M_y, (int, float)):
                M_y = np.full_like(x_vals, M_y)
            if isinstance(t_y, (int, float)):
                t_y = np.full_like(x_vals, t_y)
            if isinstance(y_y, (int, float)):
                y_y = np.full_like(x_vals, y_y)

            if not all(np.all(np.isfinite(arr)) for arr in (V_y, M_y, t_y, y_y)):
                raise ValueError

        except Exception:
            # Evaluacion punto a punto (fallback robusto)
            # En caso de que la vectorización falle por complejidad
            V_y = np.array(
                [float(self.V_x.subs(self.x, val).evalf()) for val in x_vals]
            )
            M_y = np.array(
                [float(self.M_x.subs(self.x, val).evalf()) for val in x_vals]
            )
            t_y = np.array(
                [float(self.theta_x.subs(self.x, val).evalf()) for val in x_vals]
            )
            y_y = np.array(
                [float(self.y_x.subs(self.x, val).evalf()) for val in x_vals]
            )

        # Plot
        fig, axs = plt.subplots(4, 1, figsize=(10, 12), sharex=True)
        fig.suptitle(
            "Análisis Computacional de la Viga", fontsize=16, fontweight="bold"
        )

        nombres = [
            f"Cortante, V ({self.u_fuerza})",
            f"Momento Flector, M ({self.u_momento})",
            "Pendiente, θ (rad)",
            f"Deflexión, y ({self.u_long})",
        ]
        datos = [V_y, M_y, t_y, y_y]
        colores = ["#e63946", "#f4a261", "#2a9d8f", "#264653"]

        for i in range(4):
            ax = axs[i]
            y_data = np.asarray(datos[i], dtype=float)
            ax.plot(x_vals, y_data, color=colores[i], linewidth=2)
            ax.fill_between(x_vals, 0, y_data, color=colores[i], alpha=0.3)
            ax.axhline(0, color="black", linewidth=1)
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.set_ylabel(nombres[i], fontweight="bold", fontsize=9)

            # Anotar Max y Min
            max_val = np.max(y_data)
            min_val = np.min(y_data)
            x_max = x_vals[np.argmax(y_data)]
            x_min = x_vals[np.argmin(y_data)]

            ax.plot(x_max, max_val, "ko", markersize=4)
            ax.plot(x_min, min_val, "ko", markersize=4)

            # Formato inteligente para evitar notación científica en números pequeños
            def fmt(v):
                if v == 0 or 0.01 <= abs(v) <= 999999:
                    return f"{v:.2f}"
                return f"{v:.2e}"

            ax.annotate(
                fmt(max_val),
                (x_max, max_val),
                textcoords="offset points",
                xytext=(0, 5),
                ha="center",
                fontsize=8,
            )
            ax.annotate(
                fmt(min_val),
                (x_min, min_val),
                textcoords="offset points",
                xytext=(0, -10),
                ha="center",
                fontsize=8,
            )

            # Dibujar marcas de apoyos
            for ap in self.apoyos:
                ax.axvline(x=ap, color="gray", linestyle="-.", alpha=0.5)

        axs[3].set_xlabel(f"Posición en la viga, x ({self.u_long})", fontweight="bold")

        fig.align_ylabels(axs)
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.show()


if __name__ == "__main__":
    viga = AnalizadorVigas()
    viga.solicitar_geometria()
    viga.solicitar_cargas()
    try:
        if viga.tipo_apoyos:
            viga.calcular_estatica()
            viga.generar_ecuaciones()
            viga.graficar()
    except Exception as e:
        print(f"\nOcurrió un error en el cálculo: {e}")
