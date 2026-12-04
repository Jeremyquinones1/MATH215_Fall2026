import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import time

# These are the root finding algorithms I decided to implement. Starting with Iterative algorithms (Newt, Sec) to Bisecting algorithms (Brack, False, Illinois) to a mix as seen in Deckers.
# Info on the methods for each class can be found on README

class NewtM:
    # Newton's method
    def __init__(self, function, deriv, start=3):
        self.f = function
        self.f_prime = deriv
        self.x_0 = start

    def find_Root(self, threshold=1e-12, iterations=1000):
        x_0 = self.x_0
        runs = 0
        while True:
            f_x = self.f(x_0)
            fprime_x = self.f_prime(x_0)
            if fprime_x == 0:
                return None
            x_n = x_0 - (f_x / fprime_x)
            if abs(x_n - x_0) <= threshold:
                return x_n
            runs += 1
            if runs >= iterations:
                return None
            x_0 = x_n

    def steps(self, threshold=1e-12, iterations=1000):
        x_0 = self.x_0
        runs = 0
        while True:
            f_x = self.f(x_0)
            fprime_x = self.f_prime(x_0)
            if fprime_x == 0:
                return None
            x_n = x_0 - (f_x / fprime_x)
            if abs(x_n - x_0) <= threshold:
                return runs
            runs += 1
            if runs >= iterations:
                return None
            x_0 = x_n

    def process(self, threshold=1e-12, iterations=11):
        x_0 = self.x_0
        runs = 0
        info = [(x_0, self.f(x_0), self.f_prime(x_0))]
        while True:
            f_x = self.f(x_0)
            fprime_x = self.f_prime(x_0)
            if fprime_x == 0:
                return None
            x_n = x_0 - (f_x / fprime_x)
            info.append((x_n, self.f(x_n), self.f_prime(x_n)))
            if abs(x_n - x_0) <= threshold:
                return info
            runs += 1
            if runs >= iterations:
                return info
            x_0 = x_n

    def graph(self):
        # Implement the visual representation
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()
        
        fig, ax = plt.subplots()
        ax.plot(x,f_x,label="$f(x)$",color="blue")
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5, 5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("$f(x)$")
        ax.set_title("Newton's Method")
        
        x_start, = ax.plot([],[],"ro",label="$(x_n, f(x_n))$")
        vertical_line, = ax.plot([],[],"r--")
        tangent_line, = ax.plot([],[],"g",label="Tangent Line")
        x_next, = ax.plot([],[],"go",label="$x_{n+1}$")
        ax.legend(loc="upper left")
        
        def init():
            x_start.set_data([],[])
            vertical_line.set_data([],[])
            tangent_line.set_data([],[])
            x_next.set_data([],[])
            return x_start, vertical_line, tangent_line, x_next

        def update(frame):
            x_n = steps[frame][0]
            fx_n = steps[frame][1]
            slope = steps[frame][2]
            next_point = steps[frame+1][0]
            x_start.set_data([x_n], [fx_n])
            vertical_line.set_data([x_n, x_n], [0, fx_n])
            tangent_line.set_data([x_n, next_point], [fx_n, 0])
            x_next.set_data([next_point], [0])
            return x_start, vertical_line, tangent_line, x_next

        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )
        
        plt.show()
        
    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"

        
class SecM:
    # Secant Method
    def __init__(self, function, start1=2, start2=4):
        self.f = function
        self.x_0 = start1
        self.x_1 = start2

    def find_Root(self, threshold=1e-12, iterations=1000):
        # Implement secant method
        x_0 = self.x_0
        x_1 = self.x_1
        runs = 0
        while True:
            f_x0 = self.f(x_0)
            f_x1 = self.f(x_1)
            if f_x1 - f_x0 == 0:
                # Checking for div by zero inside the auxillary function
                return None
            x_n = x_1 - f_x1 * ((x_1 - x_0) / (f_x1 - f_x0))
            if abs(x_n - x_1) <= threshold:
                return x_n
            runs += 1
            if runs >= iterations:
                return None
            x_0 = x_1
            x_1 = x_n

    def steps(self, threshold=1e-12, iterations=1000):
    # Implement secant method
        x_0 = self.x_0
        x_1 = self.x_1
        runs = 0
        while True:
            f_x0 = self.f(x_0)
            f_x1 = self.f(x_1)
            if f_x1 - f_x0 == 0:
                # Checking for div by zero inside the auxillary function
                return None
            x_n = x_1 - f_x1 * ((x_1 - x_0) / (f_x1 - f_x0))
            if abs(x_n - x_1) <= threshold:
                return runs
            runs += 1
            if runs >= iterations:
                return None
            x_0 = x_1
            x_1 = x_n

    def process(self, threshold=1e-12, iterations=11):
        # Implement secant method
        x_0 = self.x_0
        x_1 = self.x_1
        runs = 0
        info = [(x_0, x_1, self.f(x_0), self.f(x_1))]
        while True:
            f_x0 = self.f(x_0)
            f_x1 = self.f(x_1)
            if f_x1 - f_x0 == 0:
                # Checking for div by zero inside the auxillary function
                return None
            x_n = x_1 - f_x1 * ((x_1 - x_0) / (f_x1 - f_x0))
            info.append((x_1, x_n, f_x1, self.f(x_n)))
            if abs(x_n - x_1) <= threshold:
                return info
            runs += 1
            if runs >= iterations:
                return info
            x_0 = x_1
            x_1 = x_n
            
    def graph(self):
        # Implement visual representation
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()

        fig, ax = plt.subplots()
        ax.plot(x,f_x,color="blue",label=("$f(x)$"))
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5,5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("f(x)")
        ax.set_title("Secant Method")

        vertical_line, = ax.plot([],[],"r--")
        secant_line, = ax.plot([],[],"r",label="Secant Line")
        x_0, = ax.plot([],[],"yo",label="$(x_{n-1}, f(x_{n-1}))$")
        x_1, = ax.plot([],[],"ro",label="$(x_{n}, f(x_{n}))$")
        x_n, = ax.plot([],[],"go",label="$x_{n+1}$")
        ax.legend(loc="upper left")

        def init():
            x_0.set_data([],[])
            x_1.set_data([],[])
            x_n.set_data([],[])
            vertical_line.set_data([],[])
            secant_line.set_data([],[])
            return x_0, x_1, x_n, vertical_line, secant_line

        def update(frame):
            first_x = steps[frame][0]
            second_x = steps[frame][1]
            first_fx = steps[frame][2]
            second_fx = steps[frame][3]
            next_x = steps[frame+1][1]
            x_0.set_data([first_x], [first_fx])
            x_1.set_data([second_x], [second_fx])
            x_n.set_data([next_x], [0])
            vertical_line.set_data([second_x, second_x], [0, second_fx])
            # secant_line.set_data([first_x, next_x], [first_fx, 0])
            points = sorted([[first_x, first_fx], [second_x, second_fx], [next_x, 0]])
            secant_line.set_data([point[0] for point in points], [point[1] for point in points])
            return x_0, x_1, x_n, vertical_line, secant_line

        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )

        plt.show()

    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"
        

class BisM:
    # Bisection method
    def __init__(self, function, start1=-2, start2=2):
        self.f = function
        while True:
            if self.f(start1) * self.f(start2) > 0:
                print("Initial Values have same sign. (q to quit)")
                start1 = input("a = ")
                start2 = input("b = ")
                if start1 == "q":
                    break
                start1 = float(start1)
                start2 = float(start2)
            else:
                self.a = start1
                self.b = start2
                break
        if self.a > self.b:
            temp = self.b
            self.b = self.a
            self.a = temp
            
    def find_Root(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        while True:
            mid = (a + b) / 2
            f_mid = self.f(mid)
            if (b - a) / 2 <= threshold or f_mid == 0:
                return mid
            if f_mid * f_a < 0:
                b = mid
            else:
                a = mid
                f_a = f_mid
            runs += 1
            if runs >= iterations:
                return None

    def steps(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        while True:
            mid = (a + b) / 2
            f_mid = self.f(mid)
            if (b - a) / 2 <= threshold or f_mid == 0:
                return runs
            if f_mid * f_a < 0:
                b = mid
            else:
                a = mid
                f_a = f_mid
            runs += 1
            if runs >= iterations:
                return None

    def process(self, threshold=1e-12, iterations=11):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        f_b = self.f(b)
        info = []
        while True:
            mid = (a + b) / 2
            f_mid = self.f(mid)
            info.append((a,b,mid,f_mid))
            if (b - a) / 2 <= threshold or f_mid == 0:
                return info
            if f_mid * f_a < 0:
                b = mid
            else:
                a = mid
                f_a = f_mid
            runs += 1
            if runs >= iterations:
                return info

    def graph(self):
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()
        
        fig, ax = plt.subplots()
        ax.plot(x,f_x,color="blue",label=("$f(x)$"))
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5,5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("f(x)")
        ax.set_title("Bisection Method")

        a, = ax.plot([],[],"g",label="a, b")
        b, = ax.plot([],[],"g")
        mid, = ax.plot([],[],"r--",label="Midpoint")
        f_mid, = ax.plot([],[],"yo",label="$f(midpoint)$")
        ax.legend(loc="upper left")

        def init():
            a.set_data([],[])
            b.set_data([],[])
            mid.set_data([],[])
            f_mid.set_data([],[])
            return a, b, mid, f_mid

        def update(frame):
            left = steps[frame][0]
            right = steps[frame][1]
            midline = steps[frame][2]
            midpoint = steps[frame][3]
            a.set_data([left, left],[-5,5])
            b.set_data([right, right],[-5,5])
            mid.set_data([midline, midline],[-5,5])
            f_mid.set_data([midline],[midpoint])
            return a, b, mid, f_mid

        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )

        plt.show
    
    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"

        
class RegFaM:
    # False Position method
    def __init__(self, function, start1=-2, start2=2):
        self.f = function
        while True:
            if self.f(start1) * self.f(start2) > 0:
                print("Initial Values have same sign. (q to quit)")
                start1 = input("a = ")
                start2 = input("b = ")
                if start1 == "q":
                    break
                start1 = float(start1)
                start2 = float(start2)
            else:
                self.a = start1
                self.b = start2
                break
        if self.a > self.b:
            temp = self.b
            self.b = self.a
            self.a = temp

    def find_Root(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        f_b = self.f(b)
        while True:
            if f_b - f_a == 0:
                return None
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            if abs(f_c) <= threshold or f_c == 0:
                return c
            if f_c * f_a < 0:
                b = c
                f_b = f_c
            else:
                a = c
                f_a = f_c
            runs += 1
            if runs >= iterations:
                return None
                
    def steps(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        f_b = self.f(b)
        while True:
            if f_b - f_a == 0:
                return None
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            if abs(f_c) <= threshold or f_c == 0:
                return runs
            if f_c * f_a < 0:
                b = c
                f_b = f_c
            else:
                a = c
                f_a = f_c
            runs += 1
            if runs >= iterations:
                return None

    def process(self, threshold=1e-12, iterations=11):
        a = self.a
        b = self.b
        runs = 0
        f_a = self.f(a)
        f_b = self.f(b)
        info = []
        while True:
            if f_b - f_a == 0:
                return info
            f_a = self.f(a)
            f_b = self.f(b)
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            info.append((a, b, c, f_a, f_b, f_c))
            if abs(f_c) <= threshold or f_c == 0:
                return info
            if f_c * f_a < 0:
                b = c
                f_b = f_c
            else:
                a = c
                f_a = f_c
            runs += 1
            if runs >= iterations:
                return info

    def graph(self):
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()

        fig, ax = plt.subplots()
        ax.plot(x,f_x,color="blue",label=("$f(x)$"))
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5,5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("f(x)")
        ax.set_title("False Position Method")

        secant_line, = ax.plot([],[],"r-",label="Secant Line")
        c_line, = ax.plot([],[],"c--")
        a, = ax.plot([],[],"g",label="a, b")
        b, = ax.plot([],[],"g")
        c, = ax.plot([],[],"co",label="c")
        f_a, = ax.plot([],[],"ro")
        f_b, = ax.plot([],[],"ro")
        f_c, = ax.plot([],[],"yo")
        ax.legend(loc="upper left")

        def init():
            a.set_data([],[])
            b.set_data([],[])
            c.set_data([],[])
            f_a.set_data([],[])
            f_b.set_data([],[])
            f_c.set_data([],[])
            secant_line.set_data([],[])
            c_line.set_data([],[])
            return a, b, c, f_a, f_b, f_c, secant_line, c_line

        def update(frame):
            xa = steps[frame][0]
            xb = steps[frame][1]
            xc = steps[frame][2]
            fa = steps[frame][3]
            fb = steps[frame][4]
            fc = steps[frame][5]
            a.set_data([xa, xa],[-5, 5])
            b.set_data([xb, xb],[-5, 5])
            c.set_data([xc],[0])
            f_a.set_data([xa],[fa])
            f_b.set_data([xb],[fb])
            f_c.set_data([xc],[fc])
            c_line.set_data([xc, xc],[-5, 5])
            secant_line.set_data([xa, xc, xb],[fa, 0, fb])
            return a, b, c, f_a, f_b, f_c, secant_line, c_line

        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )

        plt.show()
        
    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"

        
class IllinoisM:
    # Illinois method
    def __init__(self, function, start1=-2, start2=2):
        self.f = function
        while True:
            if self.f(start1) * self.f(start2) > 0:
                print("Initial Values have same sign. (q to quit)")
                start1 = input("a = ")
                start2 = input("b = ")
                if start1 == "q":
                    break
                start1 = float(start1)
                start2 = float(start2)
            else:
                self.a = start1
                self.b = start2
                break
        if self.a > self.b:
            temp = self.b
            self.b = self.a
            self.a = temp

    def find_Root(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        a_run = 0
        b_run = 0
        f_a = self.f(a)
        f_b = self.f(b)
        while True:
            if f_b - f_a == 0:
                return None
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            if abs(f_c) <= threshold or f_c == 0:
                return c
            if f_a * f_c < 0:
                b = c
                f_b = f_c
                b_run = 0
                a_run += 1
                if a_run >= 2:
                    f_a *= 0.5
            else:
                a = c
                f_a = f_c
                a_run = 0
                b_run += 1
                if b_run >= 2:
                    f_b *= 0.5
            runs += 1
            if runs >= iterations:
                return None
                
    def steps(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        runs = 0
        a_run = 0
        b_run = 0
        f_a = self.f(a)
        f_b = self.f(b)
        while True:
            if f_b - f_a == 0:
                return None
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            if abs(f_c) <= threshold or f_c == 0:
                return runs
            if f_a * f_c < 0:
                b = c
                f_b = f_c
                b_run = 0
                a_run += 1
                if a_run >= 2:
                    f_a *= 0.5
            else:
                a = c
                f_a = f_c
                a_run = 0
                b_run += 1
                if b_run >= 2:
                    f_b *= 0.5
            runs += 1
            if runs >= iterations:
                return None

    def process(self, threshold=1e-12, iterations=11):
        a = self.a
        b = self.b
        f_a = self.f(a)
        f_b = self.f(b)
        runs = 0
        a_run = 0
        b_run = 0
        info = []
        while True:
            if f_b - f_a == 0:
                return info
            c = (a * f_b - b * f_a) / (f_b - f_a)
            f_c = self.f(c)
            info.append((a, b, c, f_a, f_b, f_c))
            if abs(f_c) <= threshold or f_c == 0:
                return info
            if f_a * f_c < 0:
                b = c
                f_b = f_c
                b_run = 0
                a_run += 1
                if a_run >= 2:
                    f_a *= 0.5
            else:
                a = c
                f_a = f_c
                a_run = 0
                b_run += 1
                if b_run >= 2:
                    f_b *= 0.5
            runs += 1
            if runs >= iterations:
                return info

    def graph(self):
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()

        fig, ax = plt.subplots()
        ax.plot(x,f_x,color="blue",label=("$f(x)$"))
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5,5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("f(x)")
        ax.set_title("Illinois Method")

        secant_line, = ax.plot([],[],"r-",label="Secant Line")
        c_line, = ax.plot([],[],"c--")
        a, = ax.plot([],[],"g",label="a, b")
        b, = ax.plot([],[],"g")
        c, = ax.plot([],[],"co",label="c")
        f_a, = ax.plot([],[],"ro")
        f_b, = ax.plot([],[],"ro")
        f_c, = ax.plot([],[],"yo")
        ax.legend(loc="upper left")

        def init():
            a.set_data([],[])
            b.set_data([],[])
            c.set_data([],[])
            f_a.set_data([],[])
            f_b.set_data([],[])
            f_c.set_data([],[])
            secant_line.set_data([],[])
            c_line.set_data([],[])
            return a, b, c, f_a, f_b, f_c, secant_line, c_line

        def update(frame):
            xa = steps[frame][0]
            xb = steps[frame][1]
            xc = steps[frame][2]
            fa = steps[frame][3]
            fb = steps[frame][4]
            fc = steps[frame][5]
            a.set_data([xa, xa],[-5, 5])
            b.set_data([xb, xb],[-5, 5])
            c.set_data([xc],[0])
            f_a.set_data([xa],[fa])
            f_b.set_data([xb],[fb])
            f_c.set_data([xc],[fc])
            c_line.set_data([xc, xc],[-5, 5])
            secant_line.set_data([xa, xc, xb],[fa, 0, fb])
            return a, b, c, f_a, f_b, f_c, secant_line, c_line

        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )

        plt.show()
                
    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"

        
class DekkerM:
    # Dekker's method
    def __init__(self, function, start1=-2, start2=2):
        self.f = function
        while True:
            if self.f(start1) * self.f(start2) > 0:
                print("Initial Values have same sign. (q to quit)")
                start1 = input("a = ")
                start2 = input("b = ")
                if start1 == "q":
                    break
                start1 = float(start1)
                start2 = float(start2)
            else:
                self.a = start1
                self.b = start2
                break
        if abs(self.f(self.a)) < abs(self.f(self.b)):
            self.a, self.b = self.b, self.a

    def find_Root(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        c = a
        f_a = self.f(a)
        f_b = self.f(b)
        f_c = f_a
        runs = 0
        while True:
            if abs(b - a) <= threshold or f_b == 0:
                return b
            mid = (a + b) / 2
            if f_b - f_c == 0:
                sec = mid
            else:
                sec = (c * f_b - b * f_c) / (f_b - f_c)
                
            c = b
            f_c = f_b
            if mid < sec < b or b < sec < mid:                
                b = sec
                f_b = self.f(sec)
            else:
                b = mid
                f_b = self.f(mid)
            if f_b * f_a > 0:
                a = c
                f_a = f_c

            if abs(self.f(a)) < abs(self.f(b)):
                a, b = b, a
                f_a, f_b = f_b, f_a

            runs += 1
            if runs >= iterations:
                return None

    def steps(self, threshold=1e-12, iterations=1000):
        a = self.a
        b = self.b
        c = a
        f_a = self.f(a)
        f_b = self.f(b)
        f_c = f_a
        runs = 0
        while True:
            if abs(b - a) <= threshold or f_b == 0:
                return runs
            mid = (a + b) / 2
            if f_b - f_c == 0:
                sec = mid
            else:
                sec = (c * f_b - b * f_c) / (f_b - f_c)
                
            c = b
            f_c = f_b
            if mid < sec < b or b < sec < mid:                
                b = sec
                f_b = self.f(sec)
            else:
                b = mid
                f_b = self.f(mid)
            if f_b * f_a > 0:
                a = c
                f_a = f_c

            if abs(self.f(a)) < abs(self.f(b)):
                a, b = b, a
                f_a, f_b = f_b, f_a

            runs += 1
            if runs >= iterations:
                return None

    def process(self, threshold=1e-12, iterations=11):
        a = self.a
        b = self.b
        c = a
        f_a = self.f(a)
        f_b = self.f(b)
        f_c = f_a
        runs = 0
        info = []
        while True:
            mid = (a + b) / 2
            f_mid = self.f(mid)
            if f_b - f_c == 0:
                sec = mid
            else:
                sec = (c * f_b - b * f_c) / (f_b - f_c)
            info.append((a, b, c, mid, f_a, f_b, f_c, f_mid, sec))
            if abs(b - a) <= threshold or f_b == 0:
                return info
            c = b
            f_c = f_b
            if mid < sec < b or b < sec < mid:                
                b = sec
                f_b = self.f(sec)
            else:
                b = mid
                f_b = f_mid
            if f_b * f_a > 0:
                a = c
                f_a = f_c

            if abs(self.f(a)) < abs(self.f(b)):
                a, b = b, a
                f_a, f_b = f_b, f_a

            runs += 1
            if runs >= iterations:
                return info

    def graph(self):
        root = self.find_Root()
        if root == None:
            origin = 0
        else:
            origin = root
        x = np.arange(origin-5, origin+5, 0.01)
        f_x = self.f(x)

        steps = self.process()

        fig, ax = plt.subplots()
        ax.plot(x,f_x,color="blue",label=("$f(x)$"))
        ax.axhline(0,color="black")
        ax.grid(True,linestyle="-")
        ax.set_xlim(origin-5,origin+5)
        ax.set_ylim(-5,5)
        ax.set_xlabel("$x$")
        ax.set_ylabel("f(x)")
        ax.set_title("Dekker's Method")

        secant_line, = ax.plot([],[],color="y",label="Secant Line")
        mid_line, = ax.plot([],[],"r--")
        b, = ax.plot([],[],"mo",label="b")
        c, = ax.plot([],[],"go",label="c")
        a, = ax.plot([],[],"mx",label="a")
        mid, = ax.plot([],[],"ro",label="Midpoint")
        s, = ax.plot([],[],"yo",label="s")
        ax.legend(loc="upper left")

        def init():
            a.set_data([],[])
            b.set_data([],[])
            c.set_data([],[])
            s.set_data([],[])
            mid.set_data([],[])
            secant_line.set_data([],[])
            mid_line.set_data([],[])
            return a, b, c, s, mid, secant_line, mid_line

        def update(frame):
            xa = steps[frame][0]
            xb = steps[frame][1]
            xc = steps[frame][2]
            xmid = steps[frame][3]
            fa = steps[frame][4]
            fb = steps[frame][5]
            fc = steps[frame][6]
            fmid = steps[frame][7]
            sec = steps[frame][8]
            a.set_data([xa],[fa])
            b.set_data([xb],[fb])
            c.set_data([xc],[fc])
            s.set_data([sec],[0])
            mid.set_data([xmid],[fmid])
            points = sorted([[xb, fb], [xc, fc], [sec, 0]])
            secant_line.set_data([point[0] for point in points],[point[1] for point in points])
            mid_line.set_data([xmid, xmid],[-5,5])
            return a, b, c, s, mid, secant_line, mid_line

        
        self.animation = animation.FuncAnimation(
            fig, update, frames=len(steps)-1, init_func=init, interval=3000
        )
        plt.show()
    
    def time(self):
        start = time.perf_counter()
        self.find_Root()
        end = time.perf_counter()
        return f"{end-start:.15f}"
        
