"""
Pattern Skeleton per ereditarietà che svolge le upcall e il collegamento alla rete
lato server
"""
from MathService import MathService
import socket

class CalculatorSkeleton(MathService):
    
    def __init__(self, port, real_service):
        self.port = port
        self.real_service = real_service
        #Imposto un socket di default che verra definito in implementazione
        self.server_socket = None
        
    def add(self, a, b):
        return self.real_service.add(a,b)
    
    def sub(self, a, b):
        return self.real_service.sub(a,b)
    
    def multiply(self, a , b):
        return self.real_service.multiply(a,b)
        
    #Funzione che crea la socket e lancia la connessione
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind(('localhost', self.port))
        self.server_socket.listen(5)
        print(f"Server avviato sulla porta: {self.port}")
        
        try:
            while True:
                conn, addr = self.server_socket.accept()
                self.handle_client(conn, addr)
            
        except KeyboardInterrupt:
            print("\nServer terminato")
        
        finally:
            self.server_socket.close()
            
    #Funzione che gestisce il dispatching del messaggio ricevuto
    #Formato: operazione,a,b
    def handle_message(self, line):
        parts = line.strip().split(",")
        
        if len(parts) != 3:
            raise ValueError("Formato richiesta non corretto, usa operazione,a,b")
    
        a = float(parts[1].strip())
        b = float(parts[2].strip())
        op = parts[0].strip()
        
        if op == "add":
            return self.add(a,b)
        elif op == "sub":
            return self.sub(a,b)
        elif op == "multiply":
            return self.multiply(a,b)
        
        raise ValueError(f"Operazione non consentita, riprovare: {op}")
    
    def handle_client(self, conn, addr):
        print(f"[SKELETON] Connessione da {addr}")
        with conn:
            #Restituisce la stringa da decifrare
            data = conn.recv(1024)
            
            if not data:
                return
            
            request = data.decode("utf-8")
            print(f"[SKELETON] Richiesta ricevuta dal client: {request}")
            
            try:
                result = self.handle_message(request)
                response = f"Ok,{result}"
                print(f"[SKELETON] Risultato inviato al client: {result}")
            except Exception as exc:
                response = f"ERR,{exc}"
                print(f"[SKELETON] Errore: {exc}")
            
            
            conn.send(response.encode('utf-8'))