import streamlit as st
from modules.funcoes import valida_cnpj, consultar_cnpj_api, limpar_cnpj


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_cnpj_com_cache(cnpj: str):
    return consultar_cnpj_api(cnpj)

# Configuração da página
st.set_page_config(
    page_title="Consulta Cadastral de CNPJ",
    page_icon="🏢",
    layout="wide"
)

st.title("🏢 Consulta Cadastral de CNPJ")
st.markdown("Digite um CNPJ (numérico ou alfanumérico) para validar o dígito verificador e consultar os dados na Receita Federal.")

# Formulário de entrada (permite submeter apertando Enter)
with st.form(key="form_consulta"):
    col_input, col_btn = st.columns([3, 1])
    with col_input:
        cnpj_input = st.text_input(
            "CNPJ",
            placeholder="Ex: 00.000.000/0001-91 ou 00000000000191",
            label_visibility="collapsed"
        )
    with col_btn:
        submit = st.form_submit_button("Validar e Consultar", use_container_width=True, type="primary")

if submit:
    if not cnpj_input.strip():
        st.warning("Por favor, digite um CNPJ antes de consultar.")
    elif not valida_cnpj(cnpj_input):
        st.error(f"❌ O CNPJ **{cnpj_input}** é inválido (falha na verificação dos dígitos).")
    else:
        st.success(f"✅ CNPJ **{cnpj_input}** validado com sucesso!")
        
        with st.spinner("Consultando base de dados..."):
            sucesso, resultado = buscar_cnpj_com_cache(cnpj_input)
        
        if not sucesso:
            st.error(resultado)
        else:
            st.divider()
            
            # Cabeçalho com Razão Social e Situação
            st.subheader(resultado.get("razao_social", "Razão Social não informada"))
            nome_fantasia = resultado.get("nome_fantasia")
            if nome_fantasia:
                st.caption(f"**Nome Fantasia:** {nome_fantasia}")

            # Destaques principais em colunas
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("CNPJ", resultado.get("cnpj", limpar_cnpj(cnpj_input)))
            c2.metric("Situação Cadastral", resultado.get("descricao_situacao_cadastral", "-"))
            c3.metric("Data de Abertura", resultado.get("data_inicio_atividade", "-"))
            c4.metric("Porte", resultado.get("porte", "-"))

            st.divider()

            # Organização em abas para facilitar a leitura
            aba_geral, aba_endereco, aba_cnaes, aba_qsa, aba_json = st.tabs([
                "📋 Dados Gerais",
                "📍 Endereço e Contato",
                "🏭 Atividades (CNAEs)",
                "👥 Quadro Societário (QSA)",
                "RAW JSON"
            ])

            with aba_geral:
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Natureza Jurídica:** {resultado.get('natureza_juridica', '-')}")
                    st.write(f"**Capital Social:** R$ {resultado.get('capital_social', 0):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                    st.write(f"**Identificador Matriz/Filial:** {resultado.get('descricao_identificador_matriz_filial', '-')}")
                with col_b:
                    simples = "Sim" if resultado.get("opcao_pelo_simples") else "Não"
                    mei = "Sim" if resultado.get("opcao_pelo_mei") else "Não"
                    st.write(f"**Optante pelo Simples Nacional:** {simples}")
                    st.write(f"**Optante pelo MEI:** {mei}")
                    st.write(f"**Data Situação Cadastral:** {resultado.get('data_situacao_cadastral', '-')}")

            with aba_endereco:
                logradouro = f"{resultado.get('descricao_tipo_de_logradouro', '')} {resultado.get('logradouro', '')}".strip()
                st.write(f"**Logradouro:** {logradouro}, nº {resultado.get('numero', 'S/N')}")
                if resultado.get("complemento"):
                    st.write(f"**Complemento:** {resultado.get('complemento')}")
                st.write(f"**Bairro:** {resultado.get('bairro', '-')}")
                st.write(f"**Município / UF:** {resultado.get('municipio', '-')} - {resultado.get('uf', '-')}")
                st.write(f"**CEP:** {resultado.get('cep', '-')}")
                st.write(f"**Telefone 1:** {resultado.get('ddd_telefone_1', '-')}")
                st.write(f"**E-mail:** {resultado.get('email') or 'Não informado'}")

            with aba_cnaes:
                st.markdown("**CNAE Principal:**")
                st.info(f"**{resultado.get('cnae_fiscal', '')}** - {resultado.get('cnae_fiscal_descricao', '')}")
                
                cnaes_sec = resultado.get("cnaes_secundarios", [])
                if cnaes_sec:
                    st.markdown("**CNAEs Secundários:**")
                    st.dataframe(cnaes_sec, use_container_width=True, hide_index=True)
                else:
                    st.write("Nenhum CNAE secundário cadastrado.")

            with aba_qsa:
                socios = resultado.get("qsa", [])
                if socios:
                    st.dataframe(socios, use_container_width=True, hide_index=True)
                else:
                    st.write("Quadro societário não disponível ou não aplicável para esta natureza jurídica.")

            with aba_json:
                st.json(resultado)