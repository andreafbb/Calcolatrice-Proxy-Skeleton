from random import choice, randint
from CalculatorProxy import CalculatorProxy

operations = ["add", "sub", "multiply"]

#Funzione che chiama il metodo scelto dell'oggetto calculator
def call_operation(calculator, a, b, op):
    if op == "add":
        return calculator.add(a,b)
    elif op == "sub":
        return calculator.sub(a,b)
    elif op == "multiply":
        return calculator.multiply(a,b)
    

if __name__ == "__main__":
    calculator = CalculatorProxy('localhost', 50052)
    
    for i in range(5):
        op = choice(operations)
        a = randint(0,100)
        b = randint(0,100)
        
        print(f"{op} -> {a}, {b} = {int(call_operation(calculator, a, b, op))}")