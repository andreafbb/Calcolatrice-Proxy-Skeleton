# Esercizio: Proxy-Skeleton per Ereditarieta (stile slide)

## Riferimento alle slide
Esercizio allineato alla parte del file `01_PYTHON_09-Programmazione_Rete_Riassunto.md` su:
- interfaccia/contratto comune;
- `Proxy` lato client;
- `Skeleton` lato server;
- flusso: chiamata locale -> serializzazione -> rete -> up-call al servizio reale.

## Obiettivo
Costruire un mini-sistema RPC senza JSON, usando un protocollo testuale semplice, per capire bene il pattern Proxy-Skeleton con ereditarieta.

---

## Traccia
Realizza le classi seguenti.

### 1) Contratto comune (come nelle slide)
Crea una classe astratta `MathService` con i metodi:
- `add(a, b)`
- `subtract(a, b)`

### 2) Servizio reale con ereditarieta
Crea:
- `BasicCalculator(MathService)` che implementa `add` e `subtract`;
- `AdvancedCalculator(BasicCalculator)` che aggiunge `multiply(a, b)`.

> Nota: `multiply` non e nel contratto base, ma e disponibile nel servizio reale.

### 3) Skeleton per ereditarieta (lato server)
Crea `MathSkeleton(MathService)` che:
- riceve richieste TCP testuali nel formato `operazione,a,b` (es. `add,10,5`);
- fa parsing della richiesta;
- esegue una up-call verso un oggetto `AdvancedCalculator`;
- risponde con:
  - `OK,risultato`
  - `ERR,messaggio`

Inoltre `MathSkeleton` deve:
- implementare `add` e `subtract` delegando al servizio reale;
- esporre anche `multiply` (fuori dal contratto base) delegando al servizio reale.

### 4) Proxy (lato client)
Crea `MathProxy(MathService)` che:
- implementa `add` e `subtract`;
- espone anche `multiply`;
- converte ogni chiamata in messaggio testuale;
- invia al server e converte la risposta in numero.

### 5) Test richiesti
Esegui dal client:
- `add(10, 5)` -> `15`
- `subtract(10, 3)` -> `7`
- `multiply(6, 7)` -> `42`
- chiamata non valida (es. `divide`) per verificare errore.

---

## Soluzione completa (tutte le classi)

### `server_proxy_skeleton.py`
```python
import socket
from abc import ABC, abstractmethod


class MathService(ABC):
    @abstractmethod
    def add(self, a, b):
        pass

    @abstractmethod
    def subtract(self, a, b):
        pass


class BasicCalculator(MathService):
    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b


class AdvancedCalculator(BasicCalculator):
    def multiply(self, a, b):
        return a * b


class MathSkeleton(MathService):
    """Skeleton lato server: parsing rete + up-call al servizio reale."""

    def __init__(self, port, real_service):
        self.port = port
        self.real_service = real_service
        self.server_socket = None

    def add(self, a, b):
        return self.real_service.add(a, b)

    def subtract(self, a, b):
        return self.real_service.subtract(a, b)

    def multiply(self, a, b):
        return self.real_service.multiply(a, b)

    def _dispatch(self, request_text):
        parts = request_text.strip().split(",")
        if len(parts) != 3:
            raise ValueError("Formato richiesta non valido. Usa: operazione,a,b")

        operation = parts[0].strip()
        a = float(parts[1].strip())
        b = float(parts[2].strip())

        if operation == "add":
            return self.add(a, b)
        if operation == "subtract":
            return self.subtract(a, b)
        if operation == "multiply":
            return self.multiply(a, b)

        raise ValueError(f"Operazione non supportata: {operation}")

    def _handle_client(self, conn, addr):
        print(f"[Skeleton] Connessione da {addr}")
        with conn:
            data = conn.recv(1024)
            if not data:
                return

            request = data.decode("utf-8")
            print(f"[Skeleton] Messaggio ricevuto: {request}")

            try:
                result = self._dispatch(request)
                response = f"OK,{result}"
                print(f"[Skeleton] Risultato inviato: {result}")
            except Exception as exc:
                response = f"ERR,{exc}"
                print(f"[Skeleton] Errore: {exc}")

            conn.sendall(response.encode("utf-8"))

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind(("127.0.0.1", self.port))
        self.server_socket.listen(5)
        print(f"[Skeleton] Server avviato su porta {self.port}")

        try:
            while True:
                conn, addr = self.server_socket.accept()
                self._handle_client(conn, addr)
        except KeyboardInterrupt:
            print("\n[Skeleton] Server terminato")
        finally:
            self.server_socket.close()


if __name__ == "__main__":
    real = AdvancedCalculator()
    skeleton = MathSkeleton(12345, real)
    skeleton.start()
```

### `client_proxy_skeleton.py`
```python
import socket
from abc import ABC, abstractmethod


class MathService(ABC):
    @abstractmethod
    def add(self, a, b):
        pass

    @abstractmethod
    def subtract(self, a, b):
        pass


class MathProxy(MathService):
    """Proxy lato client: nasconde i dettagli di rete al client."""

    def __init__(self, host, port):
        self.host = host
        self.port = port

    def _remote_call(self, operation, a, b):
        message = f"{operation},{a},{b}"

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.host, self.port))
            s.sendall(message.encode("utf-8"))
            response = s.recv(1024).decode("utf-8").strip()

        status, payload = response.split(",", 1)
        if status == "ERR":
            raise RuntimeError(payload)
        return float(payload)

    def add(self, a, b):
        return self._remote_call("add", a, b)

    def subtract(self, a, b):
        return self._remote_call("subtract", a, b)

    def multiply(self, a, b):
        return self._remote_call("multiply", a, b)


if __name__ == "__main__":
    calculator = MathProxy("127.0.0.1", 12345)

    print("add(10,5) =", int(calculator.add(10, 5)))
    print("subtract(10,3) =", int(calculator.subtract(10, 3)))
    print("multiply(6,7) =", int(calculator.multiply(6, 7)))

    try:
        print(calculator._remote_call("divide", 8, 2))
    except RuntimeError as exc:
        print("Errore atteso:", exc)
```

---

## Come provarlo
1. Avvia il server:
   ```bash
   python server_proxy_skeleton.py
   ```
2. In un altro terminale avvia il client:
   ```bash
   python client_proxy_skeleton.py
   ```
