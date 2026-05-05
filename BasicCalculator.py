#Classe che implementa i metodi basici di MathService add e sub
from MathService import MathService

class BasicCalculator(MathService):
    
    #Addizione
    def add(self, a, b):
        return a + b
    
    #Sottrazione
    def sub(self, a, b):
        return a - b