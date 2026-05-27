import math

def decimal_a_binario(n, bits):
    return format(n, f'0{bits}b')

def contar_unos(binario):
    return binario.count('1')

def difiere_en_un_bit(a, b):
    diff = 0
    for i in range(len(a)):
        if a[i] != b[i]:
            diff += 1
    return diff == 1

def combinar(a, b):
    resultado = ""
    for i in range(len(a)):
        if a[i] == b[i]:
            resultado += a[i]
        else:
            resultado += "-"
    return resultado

def cubre(implicante, minterm):
    for i in range(len(implicante)):
        if implicante[i] != "-" and implicante[i] != minterm[i]:
            return False
    return True


def mccluskey(minterms):
    max_m = max(minterms)
    bits = math.ceil(math.log2(max_m + 1))

    grupos = {}
    for m in minterms:
        b = decimal_a_binario(m, bits)
        grupos.setdefault(contar_unos(b), []).append(b)

    implicantes_primos = set()

    while True:
        nuevos_grupos = {}
        usados = set()
        claves = sorted(grupos.keys())

        for i in range(len(claves) - 1):
            grupo1 = grupos[claves[i]]
            grupo2 = grupos[claves[i + 1]]

            for a in grupo1:
                for b in grupo2:
                    if difiere_en_un_bit(a, b):
                        combinado = combinar(a, b)
                        nuevos_grupos.setdefault(
                            contar_unos(combinado.replace("-", "")),
                            []
                        ).append(combinado)
                        usados.add(a)
                        usados.add(b)

        for grupo in grupos.values():
            for termino in grupo:
                if termino not in usados:
                    implicantes_primos.add(termino)

        if not nuevos_grupos:
            break

        grupos = nuevos_grupos

    return implicantes_primos, bits


def tabla_cobertura(implicantes, minterms, bits):
    binarios = [decimal_a_binario(m, bits) for m in minterms]
    tabla = {}

    for imp in implicantes:
        tabla[imp] = []
        for b in binarios:
            if cubre(imp, b):
                tabla[imp].append(b)

    return tabla


def petrick(tabla, minterms, bits, esenciales):
    binarios = [decimal_a_binario(m, bits) for m in minterms]

    cubiertos = set()
    for e in esenciales:
        cubiertos.update(tabla[e])

    restantes = [m for m in binarios if m not in cubiertos]

    if not restantes:
        return set()

    productos = []

    for m in restantes:
        opciones = []
        for imp, cubre_lista in tabla.items():
            if m in cubre_lista:
                opciones.append({imp})
        productos.append(opciones)

    resultado = productos[0]
    for siguiente in productos[1:]:
        nuevo = []
        for a in resultado:
            for b in siguiente:
                nuevo.append(a.union(b))
        resultado = nuevo

    resultado.sort(key=lambda x: len(x))
    return resultado[0]


def a_expresion(implicantes, bits):
    variables = [chr(ord('A') + i) for i in range(bits)]
    expresion = []

    for imp in implicantes:
        termino = ""
        for i in range(bits):
            if imp[i] == "1":
                termino += variables[i]
            elif imp[i] == "0":
                termino += variables[i] + "'"
        if termino == "":
            termino = "1"
        expresion.append(termino)

    return " + ".join(expresion)


def main():
    entrada = input("Ingrese minterms separados por coma: ")
    minterms = sorted(list(set(map(int, entrada.split(",")))))

    implicantes, bits = mccluskey(minterms)
    tabla = tabla_cobertura(implicantes, minterms, bits)

    esenciales = set()
    binarios = [decimal_a_binario(m, bits) for m in minterms]

    for m in binarios:
        candidatos = [imp for imp in implicantes if m in tabla[imp]]
        if len(candidatos) == 1:
            esenciales.add(candidatos[0])

    adicionales = petrick(tabla, minterms, bits, esenciales)

    solucion_final = esenciales.union(adicionales)

    print("\nImplicantes primos:")
    print(implicantes)

    print("\nEsenciales:")
    print(esenciales)

    print("\nExpresión mínima:")
    print(a_expresion(solucion_final, bits))



main()