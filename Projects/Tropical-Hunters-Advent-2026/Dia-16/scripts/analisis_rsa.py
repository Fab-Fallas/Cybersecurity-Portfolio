
import re
import math
from pathlib import Path

# 1. Leer los parámetros RSA
datos = Path("ordenes.txt").read_bytes()

parametros = {
    nombre.decode(): int(valor)
    for nombre, valor in re.findall(
        rb"(?m)^([nec][123])\s*=\s*(\d+)", datos
    )
}

n = [parametros[f"n{i}"] for i in range(1, 4)]
e = [parametros[f"e{i}"] for i in range(1, 4)]
c = [parametros[f"c{i}"] for i in range(1, 4)]

# 2. Verificar las condiciones
assert e == [3, 3, 3]

for i in range(3):
    for j in range(i + 1, 3):
        assert math.gcd(n[i], n[j]) == 1

print("Condiciones matematicas: OK")

# 3. Teorema chino del resto
N = math.prod(n)
X = 0

for ni, ci in zip(n, c):
    Mi = N // ni
    inverso = pow(Mi, -1, ni)
    X += ci * Mi * inverso

X %= N

assert all(X % ni == ci for ni, ci in zip(n, c))

print("Reconstruccion CRT: OK")

# 4. Calcular la raiz cubica entera
inferior = 0
superior = 1 << ((X.bit_length() + 2) // 3)

while superior - inferior > 1:
    medio = (inferior + superior) // 2

    if medio ** 3 <= X:
        inferior = medio
    else:
        superior = medio

m = inferior

if m ** 3 != X:
    raise ValueError("La raiz cubica no es exacta")

print("Raiz cubica exacta: OK")

# 5. Validar contra los tres mensajes cifrados
assert all(
    pow(m, 3, ni) == ci
    for ni, ci in zip(n, c)
)

print("Validacion RSA: OK")

# 6. Convertir el numero recuperado en texto
mensaje = m.to_bytes((m.bit_length() + 7) // 8, "big")

print("\n=== MENSAJE RECUPERADO ===")
print(mensaje.decode("utf-8"))
