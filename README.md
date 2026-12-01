# 🏢 Consulta Cadastral de CNPJ

Aplicação para validação matemática (dígitos verificadores) e consulta de dados cadastrais de Pessoas Jurídicas na Receita Federal, com suporte aos formatos de **CNPJ tradicional (numérico)** e **CNPJ alfanumérico** (vigente desde julho de 2026).

O projeto disponibiliza duas frentes de operação:

1. **Aplicação Web em Python (Streamlit):** Interface interativa para execução local ou publicação contínua em servidor de rede interna (Windows Server 2019).  
2. **Versão Standalone (`consulta_cnpj.html`):** Arquivo único em HTML/JavaScript executável diretamente em qualquer navegador, sem necessidade de Python, dependências ou servidor.

---

## ✨ Funcionalidades

- **Validação de CNPJ (Numérico e Alfanumérico):** Verificação matemática dos dígitos verificadores via Módulo 11 e conversão ASCII (`validate-docbr` no Python e validação nativa em JavaScript), aceitando entradas com ou sem pontuação.  
- **Fallback Automático entre APIs Públicas:** Consulta sequencial com failover automático para evitar bloqueios por limite de requisições (`HTTP 429`):  
  1. **Minha Receita** (`https://minhareceita.org/{cnpj}`)  
  2. **BrasilAPI** (`https://brasilapi.com.br/api/cnpj/v1/{cnpj}`)  
  3. **CNPJ.ws** (`https://publica.cnpj.ws/cnpj/{cnpj}`) — com normalização automática de schema.  
- **Cache Local:** Armazenamento temporário das consultas já realizadas (`@st.cache_data` no Streamlit e `Map` em memória no HTML) para respostas instantâneas e economia de requisições.  
- **Interface Organizada:** Cartões de métricas principais, abas categorizadas (*Dados Gerais*, *Endereço e Contato*, *Atividades/CNAEs*, *Quadro Societário/QSA* e *JSON Bruto*) e botão de limpeza rápida para novas consultas.

---

## 📁 Estrutura de Diretórios

```
Consulta_CNPJ/
├── .streamlit/
│   └── config.toml          # Configuração de tema (#0fbaa3) e rede do Streamlit
├── modules/
│   └── funcoes.py           # Validação de CNPJ, limpeza de máscara e consultas com fallback
├── app.py                   # Interface web principal em Streamlit
├── consulta_cnpj.html       # Versão portátil em HTML/CSS/JS (sem dependências)
├── main.py                  # Script de teste rápido via linha de comando
├── requirements.txt         # Lista de dependências Python
└── README.md                # Documentação completa do projeto
```

---

## 💻 Instalação e Execução Local (Desenvolvimento)

### Pré-requisitos

- **Python 3.10+** instalado no sistema.

### Passo a passo

1. **Acesse a pasta do projeto:**

```sh
cd Consulta_CNPJ
```

2. **Crie e ative o ambiente virtual:**

   - **Linux / macOS:**

```sh
python3 -m venv .venv
source .venv/bin/activate
```

   - **Windows (PowerShell):**  
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```  
3. **Instale as dependências:**

```sh
pip install streamlit requests validate-docbr
```

4. **Configure o arquivo `.streamlit/config.toml`:**

   ```toml

   [theme]

   primaryColor = "#0fbaa3"

   ```

5. **Inicie a aplicação:**

```sh
streamlit run app.py
```

   O sistema estará acessível no navegador em `http://localhost:8501`.

### Uso da Versão HTML Portátil (`consulta_cnpj.html`)

Caso precise executar em máquinas sem Python instalado, copie o arquivo `consulta_cnpj.html` para qualquer computador e abra-o com duplo clique no navegador (Chrome, Edge ou Firefox). O botão **Limpar** redefine a tela e posiciona o cursor para a próxima consulta.

---

## 🖥️ Implantação em Rede Interna (Windows Server 2019\)

Para disponibilizar a aplicação Streamlit para todos os usuários da intranet de forma contínua (24/7):

### 1\. Preparar o diretório e ambiente no servidor

Copie os arquivos do projeto para `C:\Apps\Consulta_CNPJ` e configure o ambiente virtual no **PowerShell como Administrador**:

```powershell
cd C:\Apps\Consulta_CNPJ
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install streamlit requests validate-docbr
```

&nbsp;

### 2\. Configurar rede no `.streamlit/config.toml`

Edite `C:\Apps\Consulta_CNPJ\.streamlit\config.toml` para permitir conexões externas à VM:

```toml
[theme]
primaryColor = "#0fbaa3"

[server]
address = "0.0.0.0"
port = 8501
headless = true
enableCORS = false
enableXsrfProtection = false
```

&nbsp;

### 3\. Liberar a porta no Firewall do Windows

```powershell
New-NetFirewallRule -DisplayName "Streamlit Consulta CNPJ" -Direction Inbound -Protocol TCP -LocalPort 8501 -Action Allow
```

&nbsp;

### 4\. Registrar como Serviço do Windows via NSSM

O **NSSM (Non-Sucking Service Manager)** permite manter uma ou várias aplicações rodando em segundo plano (cada aplicação deve ter um nome de serviço e porta distintos).

1. Coloque o executável `nssm.exe` (64 bits) em `C:\Windows\System32\`.  
2. Registre e inicie o serviço:  
   ```powershell
   nssm install ConsultaCNPJ "C:\Apps\Consulta_CNPJ\.venv\Scripts\streamlit.exe" "run C:\Apps\Consulta_CNPJ\app.py --server.port 8501 --server.address 0.0.0.0"
   nssm set ConsultaCNPJ AppDirectory "C:\Apps\Consulta_CNPJ"
   nssm start ConsultaCNPJ
   ```  
3. *(Opcional)* Configure logs de saída para diagnóstico:  
   ```powershell
   nssm set ConsultaCNPJ AppStdout "C:\Apps\Consulta_CNPJ\logs\saida.log"
   nssm set ConsultaCNPJ AppStderr "C:\Apps\Consulta_CNPJ\logs\erro.log"
   ```

### 5\. Verificar portas em uso no servidor

Antes de publicar novas aplicações no mesmo servidor, consulte as portas ativas no PowerShell:

```powershell
Get-NetTCPConnection -State Listen | Select-Object LocalAddress, LocalPort, @{Name="Processo";Expression={(Get-Process -Id $_.OwningProcess).ProcessName}} | Sort-Object LocalPort | Format-Table -AutoSize
```

&nbsp;

### 6\. Atribuir DNS Interno e Acessar

1. Defina um **IP estático** na VM do Windows Server (ex.: `192.168.1.50`).  
2. No servidor DNS da rede (`dnsmgmt.msc`), abra **Zonas de Pesquisa Direta**, selecione o domínio interno e crie um **Novo Host (A)** apontando o nome desejado (ex.: `consultacnpj`) para o IP da VM.  
3. Os usuários da rede interna poderão acessar via navegador pelo endereço:

```
http://consultacnpj.seu-dominio.local:8501
```

   *(Em redes sem servidor DNS central, adicione a linha `192.168.1.50 consultacnpj.local` no arquivo `C:\Windows\System32\drivers\etc\hosts` das estações clientes).*

---

## 🔧 Solução de Problemas Comuns

- **`ImportError: cannot import name 'valida_cnpj'`:** Verifique se o arquivo `modules/funcoes.py` foi salvo em disco e evite misturar `sys.path.append("modules")` com `from modules.funcoes import ...` no mesmo script.  
- **`TOMLDecodeError` no `config.toml`:** Certifique-se de que a primeira linha do arquivo seja exatamente `[theme]` sem textos extras ou caracteres inválidos antes dos colchetes.  
- **`HTTP 429 (Muitas requisições)`:** O módulo `modules/funcoes.py` alterna automaticamente para as APIs secundárias; caso todas atinjam o limite simultaneamente, aguarde 1 minuto antes de realizar novas consultas não cacheadas.

---

## 🛠️ Tecnologias Utilizadas

- [**Python 3**](https://www.python.org/)  
- [**Streamlit**](https://streamlit.io/)  
- [**validate-docbr**](https://pypi.org/project/validate-docbr/)  
- [**Requests**](https://docs.python-requests.org/)  
- **HTML5 / CSS3 / JavaScript (ES6+)**  
- **NSSM (Non-Sucking Service Manager)**