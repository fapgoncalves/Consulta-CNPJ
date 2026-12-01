from validate_docbr import CNPJ

cnpj = CNPJ()

# Validar CNPJ numérico (com ou sem pontuação)
print(cnpj.validate("00.000.000/0001-91"))  # True
print(cnpj.validate("00000000000191"))      # True

# Validar o novo CNPJ alfanumérico
print(cnpj.validate("12.ABC.345/01DE-35"))  # True

# Validar uma lista de CNPJs de uma vez
lista = ["00.000.000/0001-91", "11.111.111/1111-11"]
print(cnpj.validate_list(lista))  # [True, False]

# Extras úteis: gerar e aplicar máscara
novo_cnpj = cnpj.generate(mask=True)
cnpj_formatado = cnpj.mask("00000000000191")
print(f"Novo CNPJ gerado: {novo_cnpj}")
print(f"CNPJ formatado: {cnpj_formatado}")
