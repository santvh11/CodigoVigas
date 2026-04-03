# -*- coding: utf-8 -*-
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt

class AnalizadorVigas:
    def __init__(self):
        self.x = sp.Symbol('x')
        # Geometría y propiedades
        self.L = 0.0
        self.E = 0.0
        self.I = 0.0
        self.tipo_apoyos = ""
        self.apoyos = []
        
        # Cargas almacenadas
        self.cargas_puntuales = [] # Lista de (magnitud_N, posicion_m)
        self.momentos = []         # Lista de (magnitud_Nm, posicion_m)
        self.cargas_distribuidas = [] # Lista de (funcion_simbolica, inicio_m, fin_m)
        
        # Funciones matemáticas de la viga
        self.w_x = 0  # Carga transversal
        self.V_x = 0  # Cortante
        self.M_x = 0  # Momento flector
        self.theta_x = 0 # Pendiente
        self.y_x = 0  # Deflexión

    def solicitar_geometria(self):
        """Solicita L, apoyos y propiedades de la sección (E, I)"""
    
        while True:
            try:
                self.L = float(input("Ingrese la longitud de la viga (L) en metros: "))
                if self.L <= 0: raise ValueError
                break
            except ValueError:
                print("Error: Ingrese un número positivo válido.")

        print('\nSeleccione una configuración para la viga:')
        print(' 1. Empotrada en un extremo (Cantilever)')
        print(' 2. Simplemente apoyada (2 apoyos)')

        while True:
            tipo = input('Ingrese el número de la configuración (1 o 2): ').strip()
            if tipo == "1":
                self.tipo_apoyos = "empotrada"
                break
            elif tipo == "2":
                self.tipo_apoyos = "apoyada"
                break
            print("Entrada no reconocida.")

        if self.tipo_apoyos == "empotrada":
            print('\nSeleccione la ubicación del empotramiento:')
            print(' 1. Izquierda (x = 0)')
            print(' 2. Derecha (x = L)')
            while True:
                lado = input('Ingrese el número de la ubicación del empotramiento (1 o 2): ').strip()
                if lado == "1":
                    self.apoyos = [0.0]  # x = 0
                    break
                elif lado == "2":
                    self.apoyos = [self.L] # x = L
                    break
                print("Lado no reconocido.")
        else: # apoyada
            while True:
                try:
                    ap1 = float(input("\nUbicación del primer apoyo (metros desde la izquierda): "))
                    ap2 = float(input("Ubicación del segundo apoyo (metros desde la izquierda): "))
                    if 0 <= ap1 <= self.L and 0 <= ap2 <= self.L and ap1 != ap2:
                        self.apoyos = sorted([ap1, ap2]) # Ordenamos para facilitar uso
                        break
                    print(f"Error: Las ubicaciones deben estar entre 0 y L ({self.L}) y ser distintas.")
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
                    h = float(input("Altura de la viga (m): "))
                    b = float(input("Ancho de la viga (m): "))
                    self.I = (b * h**3) / 12
                    break
                elif geom == "2":
                    r = float(input("Radio de la viga (m): "))
                    self.I = (np.pi * r**4) / 4
                    break
                elif geom == "3":
                    h = float(input("Altura total (m): "))
                    b = float(input("Ancho de las alas (m): "))
                    tw = float(input("Ancho del alma (m): "))
                    tf = float(input("Altura (grosor) de cada ala (m): "))
                    h_hueco = h - 2 * tf
                    b_hueco = (b - tw) / 2
                    self.I = (b * h**3) / 12 - 2 * (b_hueco * h_hueco**3) / 12
                    break
                else:
                    print("Geometría no reconocida.")
            except ValueError:
                print("Error de cálculo métrico, inténtalo de nuevo.")

        print('\n-- Ingreso del módulo de elasticidad de la viga --')
        print("Sugerencias:")
        print(" - Acero: 200")
        print(" - Aluminio: 70")
        while True:
            try:
                e_gpa = float(input("Ingrese el módulo E en GPa: "))
                self.E = e_gpa * 1e9  # Convertir a Pascales (N/m2)
                # Las cargas están en N y las longitudes en m, 
                # usaremos E en Pa (N/m2) y obtendremos N*m2
                self.EI_Nm2 = self.E * self.I
                break
            except:
                print("Valor no válido.")

    def solicitar_cargas(self):
        """Solicita las cargas puntuales, momentos y distribuidas"""

        print("\n" + "CONVENCIÓN: Fuerza hacia abajo = negativa. Momento antihorario = positivo." + "\n" )
        
        # Cargas puntuales
        while True:
            try:
                cp = int(input("\nCantidad de cargas puntuales: "))
                for i in range(cp):
                    print(f" -- Carga Puntual {i+1} --")
                    P = float(input(" Magnitud P (N, Ej: -10 para carga hacia abajo): "))
                    x_pos = float(input(" Ubicación x (m): "))
                    if 0 <= x_pos <= self.L:
                        self.cargas_puntuales.append((P, x_pos))
                    else:
                        print("La posición debe estar dentro de la viga. No se tomará en cuenta esta carga")
                break
            except:
                print("Entrada no válida.")

        # Momentos puntuales
        while True:
            try:
                cm = int(input("\nCantidad de momentos aplicados directamente: "))
                for i in range(cm):
                    print(f" -- Momento {i+1} --")
                    M = float(input(" Magnitud (N·m): "))
                    x_pos = float(input(" Ubicación x (m): "))
                    if 0 <= x_pos <= self.L:
                        self.momentos.append((M, x_pos))
                    else:
                        print("La posición debe estar dentro de la viga. No se tomará en cuenta este momento.")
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
                    tipo = input(' Ingrese el número del tipo (1 o 2): ').strip()
                    x_i = float(input(" Inicio en x (m): "))
                    x_f = float(input(" Fin en x (m): "))
                    
                    if not (0 <= x_i < x_f <= self.L):
                        print(" Rango inválido (debe cumplir 0 <= x_i < x_f <= L). Carga descartada.")
                        continue
                        
                    if tipo == "1":
                        mag = float(input(" Intensidad en y (N/m, Ej: -5 para bajar): "))
                        expr = sp.sympify(mag)
                    elif tipo == "2":
                        expr_str = input(' Función q(x) en N/m (ej. "-3*x**2", "-10*sin(x)"): ')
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
        print(f" Σ Fy  = {S_Fy:.2f} N")
        print(f" Σ M_0 = {S_M0:.2f} N·m")
        
        if self.tipo_apoyos == "empotrada":
            x_emp = self.apoyos[0]
            Ry = sp.Symbol('Ry')
            M_emp = sp.Symbol('M_emp')
            
            eq_fy = sp.Eq(S_Fy + Ry, 0)
            eq_m  = sp.Eq(S_M0 + M_emp + Ry * x_emp, 0)
            
            sol = sp.solve((eq_fy, eq_m), (Ry, M_emp))
            self.R1 = float(sol[Ry])
            self.M_empotramiento = float(sol[M_emp])
            
            print(f"\nReacciones en empotramiento (x={x_emp} m):")
            print(f" Fuerza en Y = {self.R1:.2f} N")
            print(f" Momento = {self.M_empotramiento:.2f} N·m")
            
        else: # apoyada
            x1, x2 = self.apoyos
            R1 = sp.Symbol('R1')
            R2 = sp.Symbol('R2')
            
            eq_fy = sp.Eq(S_Fy + R1 + R2, 0)
            eq_m  = sp.Eq(S_M0 + R1*x1 + R2*x2, 0)
            
            sol = sp.solve((eq_fy, eq_m), (R1, R2))
            self.R1 = float(sol[R1])
            self.R2 = float(sol[R2])
            
            print(f"\nReacciones en apoyos simples:")
            print(f" R1 (x={x1} m) = {self.R1:.2f} N")
            print(f" R2 (x={x2} m) = {self.R2:.2f} N")

    def generar_ecuaciones(self):
        """Construye las funciones usando la convención de funciones de singularidad de Sympy y calcula la resistencia."""
        print("Calculando ecuaciones de Bernoulli")
        
        self.q_x = 0
        
        for P, pos in self.cargas_puntuales:
            self.q_x += P * sp.SingularityFunction(self.x, pos, -1)
            
        for expr, xi, xf in self.cargas_distribuidas:
            self.q_x += expr * sp.SingularityFunction(self.x, xi, 0)
            self.q_x -= expr * sp.SingularityFunction(self.x, xf, 0)
            
        if self.tipo_apoyos == "empotrada":
            self.q_x += self.R1 * sp.SingularityFunction(self.x, self.apoyos[0], -1)
            self.q_x -= self.M_empotramiento * sp.SingularityFunction(self.x, self.apoyos[0], -2)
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
        
        C1, C2 = sp.symbols('C1 C2')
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
        V_num = sp.lambdify(self.x, self.V_x.rewrite(sp.Piecewise), 'numpy')
        M_num = sp.lambdify(self.x, self.M_x.rewrite(sp.Piecewise), 'numpy')
        theta_num = sp.lambdify(self.x, self.theta_x.rewrite(sp.Piecewise), 'numpy')
        y_num = sp.lambdify(self.x, self.y_x.rewrite(sp.Piecewise), 'numpy')
        
        try:
            # Se calculan los valores de y para todos los x_vals
            V_y = V_num(x_vals)
            M_y = M_num(x_vals)
            t_y = theta_num(x_vals)
            y_y = y_num(x_vals)

            # En caso de que NumPy devuelva un escalar, vectorizar el resultado (ej. Cortante constante).
            if isinstance(V_y, (int, float)): V_y = np.full_like(x_vals, V_y)
            if isinstance(M_y, (int, float)): M_y = np.full_like(x_vals, M_y)
            if isinstance(t_y, (int, float)): t_y = np.full_like(x_vals, t_y)
            if isinstance(y_y, (int, float)): y_y = np.full_like(x_vals, y_y)

        except Exception:
            # Evaluacion punto a punto (fallback robusto)
            # En caso de que la vectorización falle por complejidad
            V_y = np.array([float(self.V_x.subs(self.x, val).evalf()) for val in x_vals])
            M_y = np.array([float(self.M_x.subs(self.x, val).evalf()) for val in x_vals])
            t_y = np.array([float(self.theta_x.subs(self.x, val).evalf()) for val in x_vals])
            y_y = np.array([float(self.y_x.subs(self.x, val).evalf()) for val in x_vals])

        # Plot
        fig, axs = plt.subplots(4, 1, figsize=(10, 12), sharex=True)
        fig.suptitle('Análisis Computacional de la Viga', fontsize=16, fontweight='bold')
        
        nombres = ['Cortante, V (N)', 'Momento Flector, M (N·m)', 'Pendiente, θ (rad)', 'Deflexión, y (m)']
        datos = [V_y, M_y, t_y, y_y]
        colores = ['#e63946', '#f4a261', '#2a9d8f', '#264653']
        
        for i in range(4):
            ax = axs[i]
            y_data = np.asarray(datos[i], dtype=float)
            ax.plot(x_vals, y_data, color=colores[i], linewidth=2)
            ax.fill_between(x_vals, 0, y_data, color=colores[i], alpha=0.3)
            ax.axhline(0, color='black', linewidth=1)
            ax.grid(True, linestyle='--', alpha=0.6)
            ax.set_ylabel(nombres[i], fontweight='bold')
            
            # Anotar Max y Min
            max_val = np.max(y_data)
            min_val = np.min(y_data)
            x_max = x_vals[np.argmax(y_data)]
            x_min = x_vals[np.argmin(y_data)]
            
            ax.plot(x_max, max_val, 'ko', markersize=4)
            ax.plot(x_min, min_val, 'ko', markersize=4)

            # Formato inteligente para evitar notación científica en números pequeños
            def fmt(v):
                if v == 0 or 0.01 <= abs(v) <= 999999:
                    return f"{v:.2f}"
                return f"{v:.2e}"
            
            ax.annotate(fmt(max_val), (x_max, max_val), textcoords="offset points", xytext=(0,5), ha='center', fontsize=8)
            ax.annotate(fmt(min_val), (x_min, min_val), textcoords="offset points", xytext=(0,-10), ha='center', fontsize=8)

            # Dibujar marcas de apoyos
            for ap in self.apoyos:
                ax.axvline(x=ap, color='gray', linestyle='-.', alpha=0.5)

        axs[3].set_xlabel('Posición en la viga, x (m)', fontweight='bold')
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

