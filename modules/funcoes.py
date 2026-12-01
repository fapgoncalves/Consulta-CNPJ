import re
import requests
from validate_docbr import CNPJ

_cnpj_validator = CNPJ()

def limpar_cnpj(dado_cnpj: str) -> str:
    """Remove pontos, barras, traços e espaços, mantendo letras e números."""
    return re.sub(r'[^0-9A-Za-z]', '', dado_cnpj).upper()

def valida_cnpj(dado_cnpj: str) -> bool:
    """Valida CNPJ numérico ou alfanumérico."""
    if not dado_cnpj:
        return False
    return _cnpj_validator.validate(dado_cnpj)

def _normalizar_cnpj_ws(dados: dict) -> dict:
    """Converte o JSON da CNPJ.ws para o mesmo padrão da BrasilAPI/Minha Receita."""
    estab = dados.get("estabelecimento", {})
    simples = dados.get("simples") or {}
    cidade = estab.get("cidade") or {}
    estado = estab.get("estado") or {}
    ativ_principal = estab.get("atividade_principal") or {}
    
    cnaes_sec = [
        {"codigo": item.get("id"), "descricao": item.get("descricao")}
        for item in estab.get("atividades_secundarias", [])
    ]
    
    socios = [
        {
            "nome_socio": s.get("nome"),
            "qualificacao_socio": (s.get("qualificacao_socio") or {}).get("descricao"),
            "data_entrada_sociedade": s.get("data_entrada")
        }
        for s in dados.get("socios", [])
    ]

    return {
        "cnpj": estab.get("cnpj"),
        "razao_social": dados.get("razao_social"),
        "nome_fantasia": estab.get("nome_fantasia"),
        "descricao_situacao_cadastral": estab.get("situacao_cadastral"),
        "data_situacao_cadastral": estab.get("data_situacao_cadastral"),
        "data_inicio_atividade": estab.get("data_inicio_atividade"),
        "porte": (dados.get("porte") or {}).get("descricao"),
        "natureza_juridica": (dados.get("natureza_juridica") or {}).get("descricao"),
        "capital_social": float(dados.get("capital_social") or 0),
        "descricao_identificador_matriz_filial": estab.get("tipo"),
        "opcao_pelo_simples": simples.get("simples") == "Sim",
        "opcao_pelo_mei": simples.get("mei") == "Sim",
        "descricao_tipo_de_logradouro": estab.get("tipo_logradouro"),
        "logradouro": estab.get("logradouro"),
        "numero": estab.get("numero"),
        "complemento": estab.get("complemento"),
        "bairro": estab.get("bairro"),
        "municipio": cidade.get("nome"),
        "uf": estado.get("sigla"),
        "cep": estab.get("cep"),
        "ddd_telefone_1": f"{estab.get('ddd1', '')}{estab.get('telefone1', '')}",
        "email": estab.get("email"),
        "cnae_fiscal": ativ_principal.get("id"),
        "cnae_fiscal_descricao": ativ_principal.get("descricao"),
        "cnaes_secundarios": cnaes_sec,
        "qsa": socios,
        "_fonte_api": "CNPJ.ws"
    }

def consultar_cnpj_api(dado_cnpj: str) -> tuple[bool, dict | str]:
    """
    Consulta o CNPJ tentando múltiplas APIs em sequência (fallback)
    para evitar bloqueios por limite de requisições (HTTP 429).
    """
    cnpj_limpo = limpar_cnpj(dado_cnpj)
    headers = {"User-Agent": "ConsultaCNPJApp/1.0"}

    # 1ª tentativa: Minha Receita (rápida e mesmo schema da BrasilAPI)
    try:
        resp = requests.get(f"https://minhareceita.org/{cnpj_limpo}", headers=headers, timeout=8)
        if resp.status_code == 200:
            dados = resp.json()
            dados["_fonte_api"] = "Minha Receita"
            return True, dados
        elif resp.status_code == 404:
            return False, "CNPJ válido matematicamente, mas não encontrado na base da Receita Federal."
    except requests.RequestException:
        pass

    # 2ª tentativa: BrasilAPI
    try:
        resp = requests.get(f"https://brasilapi.com.br/api/cnpj/v1/{cnpj_limpo}", headers=headers, timeout=8)
        if resp.status_code == 200:
            dados = resp.json()
            dados["_fonte_api"] = "BrasilAPI"
            return True, dados
    except requests.RequestException:
        pass

    # 3ª tentativa: CNPJ.ws (com normalização de campos)
    try:
        resp = requests.get(f"https://publica.cnpj.ws/cnpj/{cnpj_limpo}", headers=headers, timeout=10)
        if resp.status_code == 200:
            return True, _normalizar_cnpj_ws(resp.json())
        elif resp.status_code == 429:
            return False, "Todas as APIs gratuitas atingiram o limite temporário de requisições. Aguarde 1 minuto."
    except requests.RequestException as e:
        return False, f"Erro de conexão ao consultar as APIs: {e}"

    return False, "Não foi possível obter os dados nas APIs disponíveis no momento."