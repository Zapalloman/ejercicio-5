#asignacion de buses
#datos
N_VARS = 6  #variables 
N_REST = 6  #restricciones

#coeficientes funcion objetivo: min z = x1+x2+x3+x4+x5+x6
C_OBJ = [1, 1, 1, 1, 1, 1]

#restricciones
A = [
    [1, 0, 0, 0, 0, 1],  # x6 + x1 >= 14
    [1, 1, 0, 0, 0, 0],  # x1 + x2 >= 6
    [0, 1, 1, 0, 0, 0],  # x2 + x3 >= 12
    [0, 0, 1, 1, 0, 0],  # x3 + x4 >= 5
    [0, 0, 0, 1, 1, 0],  # x4 + x5 >= 11
    [0, 0, 0, 0, 1, 1],  # x5 + x6 >= 8
]
B = [14, 6, 12, 5, 11, 8]  #lado derecho de cada restriccion

M = 100000  # penalizacion Big-M
N_TOTAL = N_VARS + N_REST + N_REST  # columnas: x + holgura + artificiales
N_COLS = N_TOTAL + 1                # +1 para el lado derecho (RHS)
N_ROWS = N_REST + 1                 # +1 para la fila objetivo

T = [[0.0] * N_COLS for _ in range(N_ROWS)]

# Llenar filas de restricciones
for i in range(N_REST):
    for j in range(N_VARS):
        T[i][j] = float(A[i][j])
    T[i][N_VARS + i] = -1.0          
    T[i][N_VARS + N_REST + i] = 1.0   
    T[i][N_COLS - 1] = float(B[i])    

# Fila objetivo
obj = N_ROWS - 1
for j in range(N_VARS):
    T[obj][j] = float(C_OBJ[j])
for j in range(N_REST):
    T[obj][N_VARS + N_REST + j] = M

#restar M * cada fila
for i in range(N_REST):
    for j in range(N_COLS):
        T[obj][j] -= M * T[i][j]


base = [N_VARS + N_REST + i for i in range(N_REST)]


for _ in range(200):
    col_piv = -1
    min_val = -1e-9
    for j in range(N_COLS - 1):
        if T[obj][j] < min_val:
            min_val = T[obj][j]
            col_piv = j
    if col_piv == -1:
        break  # óptimo alcanzado
   
    fil_piv = -1
    min_ratio = float('inf')
    for i in range(N_ROWS - 1):
        if T[i][col_piv] > 1e-9:
            ratio = T[i][N_COLS - 1] / T[i][col_piv]
            if ratio < min_ratio:
                min_ratio = ratio
                fil_piv = i

    if fil_piv == -1:
        print("problema no acotado")
        break

    #pivotear
    piv = T[fil_piv][col_piv]
    for j in range(N_COLS):
        T[fil_piv][j] /= piv
    for i in range(N_ROWS):
        if i != fil_piv:
            f = T[i][col_piv]
            if abs(f) > 1e-12:
                for j in range(N_COLS):
                    T[i][j] -= f * T[fil_piv][j]

    base[fil_piv] = col_piv


sol = [0] * N_VARS
for i in range(N_REST):
    if base[i] < N_VARS:
        sol[base[i]] = int(round(T[i][N_COLS - 1]))

z = sum(sol)

turnos = [
    "12 a.m. –  8 a.m.", " 4 a.m. – 12 p.m.", " 8 a.m. –  4 p.m.",
    "12 p.m. –  8 p.m.", " 4 p.m. – 12 a.m.", " 8 p.m. –  4 a.m.",
]
intervalos = [
    "12 a.m. –  4 a.m.", " 4 a.m. –  8 a.m.", " 8 a.m. – 12 p.m.",
    "12 p.m. –  4 p.m.", " 4 p.m. –  8 p.m.", " 8 p.m. – 12 a.m.",
]

print("\n")
print("SOLUCION — asignacion de buses")
print("\n")
for i in range(N_VARS):
    print(f"x{i+1} = {sol[i]:3d}   (turno {turnos[i]})")
print("\n")
print(f"valor optimo z = {z}")
print("\n")

print("\nverificacion de restricciones:")
for i in range(N_REST):
    lhs = sum(A[i][j] * sol[j] for j in range(N_VARS))
    ok = ":)" if lhs >= B[i] else ":("
    print(f"{intervalos[i]}:  {lhs:3d} >= {B[i]:2d}  {ok}")
print("\n")
