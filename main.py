from sys import path
path.append("modules")

from funcoes import valida_cnpj

cnpj_input = input("Digite o CNPJ para validação: ")
if valida_cnpj(cnpj_input):
    print("CNPJ válido!")
else:
    print("CNPJ inválido!")
    