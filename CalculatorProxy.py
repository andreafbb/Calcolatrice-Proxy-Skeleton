from MathService import MathService
import socket

#Qui bisogna scrivere un client che genera la stringa operazione,a,b da inviare al server
class CalculatorProxy(MathService):
    def __init__(self, host, port):
        self.host = host
        self.port = port
        
    #Funzione che chiamano i metodi ereditati dalle classi
    #che implementano la calcolatrice
    def call_function(self, op, a, b):
        
        message = f"{op},{a},{b}"
        #Apro la connessione lato client per ogni chiamata
        #che corrisponde ad un invio di un messaggio
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            
            #Invio il messaggio al server
            s.connect((self.host, self.port))
            s.send(message.encode('utf-8'))
            
            #Ricevo un formato che regolarmente dovrebbe essere
            #Ok,risultato
            response = s.recv(1024).decode('utf-8').strip()

            if "," not in response:
                raise RuntimeError(f"Risposta server non valida: {response}")

            status, result = response.split(",", 1)
            status = status.strip().upper()
            result = result.strip()
            
            if status == "ERR":
                raise RuntimeError(result)

            if status != "OK":
                raise RuntimeError(f"Stato risposta sconosciuto: {status}")

            try:
                return float(result)
            except ValueError as exc:
                raise RuntimeError(f"Risultato non numerico ricevuto: {result}") from exc
    
    def add(self, a, b):
        return self.call_function("add", a, b)
    
    def sub(self, a, b):
        return self.call_function("sub", a, b)
    
    def multiply(self, a, b):
        return self.call_function("multiply", a, b)
