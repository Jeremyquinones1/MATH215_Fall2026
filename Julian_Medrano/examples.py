# These are just some of the examples I used to check if my methods were working correctly.
# Uncomment anything you'd like (start with either uncommenting a function or changing it yourself)

def f(x):
    return x**2 - x - 1
def f_prime(x):
    return 2*x - 1

# # OR alternatively...

# def f(x):
#     return x**3 - x**2 - x - 1
# def f_prime(x):
#     return 3*x**2 - 2*x - 1


print("Newton's Method:")
newt = NewtM(f,f_prime,4)
print(newt.f_prime(2))
root = newt.find_Root()
print(root)
print(newt.time())
print(newt.steps())
# print(newt.process())
# newt.graph()
# newt.animation.save("newtMethod_goldenRatio.gif", writer="pillow",fps=1/3)

print("\nSecant Method:")
sec = SecM(f,1,2)
root = sec.find_Root()
print(root)
print(sec.time())
print(sec.steps())
# sec.graph()
# sec.animation.save("secMethod_goldenRatio.gif", writer="pillow",fps=1/3)

print("\nBisection Method:")
bisection = BisM(f,0,3)
root = bisection.find_Root()
print(root)
print(bisection.time())
print(bisection.steps())
# bisection.graph()
# bisection.animation.save("bisectMethod_goldenRatio.gif", writer="pillow",fps=1/3)

print("\nFalse Position Method:")
fp = RegFaM(f,0,3)
root = fp.find_Root()
print(root)
print(fp.time())
print(fp.steps())
# fp.graph()
# fp.animation.save("refalsiMethod_goldenRatio.gif", writer="pillow",fps=1/3)

print("\nIllinois Method:")
illinois = IllinoisM(f,0,3)
root = illinois.find_Root()
print(root)
print(illinois.time())
print(illinois.steps())
# illinois.graph()
# illinois.animation.save("illinoisMethod_goldenRatio.gif", writer="pillow",fps=1/3)

print("\nDekker's Method:")
dek = DekkerM(f,0,3)
root = dek.find_Root()
print(root)
print(dek.time())
print(dek.steps())
# dek.graph()
# dek.animation.save("dekkerMethod_goldenRatio.gif", writer="pillow",fps=1/3)
