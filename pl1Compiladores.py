def es_letra(ch):
    return ('a' <= ch <= 'z') or ('A' <= ch <= 'Z')

def es_digito(ch):
    return '0' <= ch <= '9'


class AFD:
    def __init__(self, estados, alfabeto, transiciones, inicio, aceptacion):
        self.estados = estados
        self.alfabeto = alfabeto
        self.transiciones = transiciones
        self.inicio = inicio            
        self.aceptacion = aceptacion

    def ejecutar(self, cadena):
        q = self.inicio
        for ch in cadena:
            simbolo = ch
            if simbolo not in self.alfabeto:
                if 'OTRO' in self.alfabeto:
                    simbolo = 'OTRO'
                else:
                    return False
            siguiente = self.transiciones.get((q, simbolo))
            if siguiente is None:
                return False
            q = siguiente
        return q in self.aceptacion


def construir_afd_identificador():
    letras = set([chr(c) for c in range(ord('a'), ord('z')+1)]) | \
             set([chr(c) for c in range(ord('A'), ord('Z')+1)])
    digitos = set([chr(c) for c in range(ord('0'), ord('9')+1)])
    alfabeto = letras | digitos | {'OTRO'}
    estados = {'q0', 'qID', 'qPozo'}

    T = {}
    for ch in letras:
        T[('q0', ch)] = 'qID'
    for ch in digitos | {'OTRO'}:
        T[('q0', ch)] = 'qPozo'

    for ch in letras | digitos:
        T[('qID', ch)] = 'qID'
    T[('qID', 'OTRO')] = 'qPozo'

    for ch in alfabeto:
        T[('qPozo', ch)] = 'qPozo'

    return AFD(estados, alfabeto, T, 'q0', {'qID'})



def construir_afd_par_de_a():
    estados = {'qPar', 'qImpar'}
    alfabeto = {'a', 'b'}
    T = {
        ('qPar',   'a'): 'qImpar',
        ('qPar',   'b'): 'qPar',
        ('qImpar', 'a'): 'qPar',
        ('qImpar', 'b'): 'qImpar',
    }
    return AFD(estados, alfabeto, T, 'qPar', {'qPar'})


def construir_afd_flotante():
    digitos = set([chr(c) for c in range(ord('0'), ord('9')+1)])
    alfabeto = digitos | set(['+', '-', '.'])
    estados = {'q0', 'qSigno', 'qEntera', 'qPunto', 'qFrac', 'qPozo'}
    T = {}
    for d in digitos:
        T[('q0', d)] = 'qEntera'
    T[('q0', '+')] = 'qSigno'
    T[('q0', '-')] = 'qSigno'
    T[('q0', '.')] = 'qPozo'
    for d in digitos:
        T[('qSigno', d)] = 'qEntera'
    for c in ['+', '-', '.']:
        T[('qSigno', c)] = 'qPozo'

    for d in digitos:
        T[('qEntera', d)] = 'qEntera'
    T[('qEntera', '.')] = 'qPunto'
    for c in ['+', '-']:
        T[('qEntera', c)] = 'qPozo'
    for d in digitos:
        T[('qPunto', d)] = 'qFrac'
    for c in ['.', '+', '-']:
        T[('qPunto', c)] = 'qPozo'
    for d in digitos:
        T[('qFrac', d)] = 'qFrac'
    for c in ['.', '+', '-']:
        T[('qFrac', c)] = 'qPozo'
    for st in estados:
        for ch in alfabeto:
            if (st, ch) not in T:
                T[(st, ch)] = 'qPozo'

    aceptacion = {'qEntera', 'qFrac'}
    return AFD(estados, alfabeto, T, 'q0', aceptacion)


def tokenizar_expresion(cadena):
    tokens = []
    i, n = 0, len(cadena)
    espero_valor = True  

    while i < n:
        ch = cadena[i]
        if ch in (' ', '\t', '\n'):
            i += 1
            continue


        if ch in '+-':
            if espero_valor:
                if i + 1 < n and es_digito(cadena[i+1]):
                    j = i + 1
                    while j < n and es_digito(cadena[j]):
                        j += 1
                    if j < n and cadena[j] == '.':
                        k = j + 1
                        if k < n and es_digito(cadena[k]):
                            j = k + 1
                            while j < n and es_digito(cadena[j]):
                                j += 1
                        else:
                            return ['INVALIDA']
                    tokens.append('FLOTANTE')
                    i = j
                    espero_valor = False
                    continue
                else:
                    return ['INVALIDA']
            else:
                tokens.append('OPERADOR')
                i += 1
                espero_valor = True
                continue

        if es_digito(ch):
            j = i
            while j < n and es_digito(cadena[j]):
                j += 1
            if j < n and cadena[j] == '.':
                k = j + 1
                if k < n and es_digito(cadena[k]):
                    j = k + 1
                    while j < n and es_digito(cadena[j]):
                        j += 1
            tokens.append('FLOTANTE')
            i = j
            espero_valor = False
            continue

        
        if es_letra(ch):
            j = i + 1
            while j < n and (es_letra(cadena[j]) or es_digito(cadena[j])):
                j += 1
            tokens.append('IDENT')
            i = j
            espero_valor = False
            continue

        return ['INVALIDA']

    tokens.append('FIN')
    return tokens

def afd_tokens_acepta(tokens):
    estado = 'qEsperoToken'   
    for tk in tokens:
        if estado == 'qEsperoToken':
            if tk in ('IDENT', 'FLOTANTE'):
                estado = 'qEsperoOperador'
            else:
                return False
        elif estado == 'qEsperoOperador':
            if tk == 'OPERADOR':
                estado = 'qEsperoToken'
            elif tk == 'FIN':
                return True
            else:
                return False
    return estado == 'qEsperoOperador' 

def comprobar_expresion(cadena):
    toks = tokenizar_expresion(cadena)
    if toks == ['INVALIDA']:
        return False
    return afd_tokens_acepta(toks)


def main():
    afd_identificador = construir_afd_identificador()
    afd_par_de_a = construir_afd_par_de_a()
    afd_flotante = construir_afd_flotante()

    menu = (
        "\nSelecciona caso:\n"
        "  a) Identificador (letra seguida de letras/dígitos)\n"
        "  b) Cadenas en {a,b} con número par de 'a'\n"
        "  c) Número en coma flotante (entero o con decimales, signo opcional)\n"
        "  d) Expresiones de suma/resta entre variables y/o números\n"
        "  q) Salir\n"
        "Opción: "
    )

    while True:
        op = input(menu).strip().lower()
        if op == 'q':
            print("¡Hasta luego!")
            break
        if op not in ('a', 'b', 'c', 'd'):
            print("Opción no válida.\n")
            continue

        print("Introduce cadenas para analizar (línea vacía para volver al menú):")
        while True:
            s = input("  > ")
            if s == "":
                break

            if op == 'a':
                q = afd_identificador.inicio
                ok = True
                for ch in s:
                    simbolo = ch if (es_letra(ch) or es_digito(ch)) else 'OTRO'
                    siguiente = afd_identificador.transiciones.get((q, simbolo))
                    if siguiente is None:
                        ok = False
                        break
                    q = siguiente
                ok = ok and (q in afd_identificador.aceptacion)

            elif op == 'b':
                if any(ch not in ('a', 'b') for ch in s):
                    ok = False
                else:
                    ok = afd_par_de_a.ejecutar(s)

            elif op == 'c':
                if any((not es_digito(ch)) and ch not in ('+', '-', '.') for ch in s):
                    ok = False
                else:
                    ok = afd_flotante.ejecutar(s)

            else:  
                ok = comprobar_expresion(s)

            print("  ✓ ACEPTA" if ok else "  ✗ RECHAZA")

if __name__ == "__main__":
    main()