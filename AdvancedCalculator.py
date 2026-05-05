#Classe che implementa un metodo aggiuntivo, oltre ad add e sub, multiply, derivata da BasicCalculator
from BasicCalculator import BasicCalculator

class AdvancedCalculator(BasicCalculator):
    
    def multiply(self, a , b):
        return a * b