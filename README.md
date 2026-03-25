# 📚 Sistema de Gestão de Biblioteca Virtual

Um sistema completo de gerenciamento de bibliotecas desenvolvido em **Python** utilizando o framework **Streamlit**. O projeto oferece uma interface web interativa para controle de acervo, gestão de autores e administração de infraestrutura (bibliotecas e corredores), com persistência de dados em JSON.

## 🚀 Funcionalidades

### 👤 Acesso Público (Visitantes)
* **Dashboard Interativo:** Visualização de métricas (total de livros, bibliotecas) e gráficos (livros por biblioteca, autores mais populares).
* **Consulta Avançada:** Busca inteligente por título, autor ou ano de lançamento.
* **Navegação Hierárquica:** Explorar o acervo filtrando por Biblioteca > Corredor > Livros.
* **Exportação de Dados:** Download do acervo completo em formato **CSV** (compatível com Excel).

### 🔐 Acesso Restrito (Bibliotecários)
* **Gestão de Livros:** Adicionar, editar e excluir livros do acervo.
* **Gestão de Autores:**
    * *Renomeação em Massa:* Corrige o nome de um autor em todos os livros de uma vez.
    * *Exclusão em Cascata:* Remove todas as obras de um autor específico.

### 👑 Acesso Administrativo (Mestre)
* **Gestão de Infraestrutura:** Criar, renomear e excluir **Bibliotecas** e **Corredores**.
* **Validação de Dados:** O sistema impede a criação de corredores com nomes duplicados na mesma biblioteca.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.8+**
* **Streamlit:** Interface gráfica web.
* **Pandas:** Manipulação de dados e geração de gráficos.
* **JSON:** Persistência de dados local (Banco de dados leve).
* **OS/Time:** Manipulação de sistema e feedback visual.

---

## 📁 Arquitetura do Projeto

O código foi refatorado utilizando o padrão de separação de responsabilidades (MVC adaptado), garantindo um código limpo, modular e de fácil manutenção:

```text
📦 biblioteca-virtual
 ┣ 📂 data/
 ┃ ┗ 📜 dados_biblioteca.json   # Banco de dados gerado automaticamente
 ┣ 📂 src/
 ┃ ┣ 📜 classes.py              # Modelos de dados Orientados a Objetos (Servidor, Biblioteca, Corredor, Livro)
 ┃ ┗ 📜 funcoes.py              # Regras de negócio, autenticação e manipulação do JSON
 ┣ 📜 .gitignore                # Arquivos ignorados pelo controle de versão
 ┣ 📜 app.py                    # Arquivo principal e interface gráfica (Streamlit)
 ┣ 📜 requirements.txt          # Dependências do projeto
 ┗ 📜 README.md                 # Documentação
```

---

## ⚙️ Instalação e Execução

Siga os passos abaixo para rodar o projeto localmente na sua máquina:

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git](https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git)
   cd NOME_DO_REPOSITORIO
   ```

2. **Crie e ative o Ambiente Virtual (Recomendado):**
   * No Windows:
     ```bash
     python -m venv .venv
     .\.venv\Scripts\activate
     ```
   * No Linux/Mac:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute a aplicação:**
   ```bash
   streamlit run app.py
   ```
   *O sistema abrirá automaticamente no seu navegador padrão no endereço `http://localhost:8501`.*

---

## 🔑 Credenciais de Acesso (Demo)

O sistema possui um controle de autenticação simples para fins de demonstração. Utilize as credenciais abaixo para explorar os diferentes níveis de permissão do sistema:

| Nível de Acesso | Usuário | Senha | Permissões |
| :--- | :--- | :--- | :--- |
| **Mestre (Admin)** | `admin` | `admin123` | Acesso total (Gerenciar Infraestrutura, Bibliotecas e Corredores). |
| **Bibliotecário** | `joao` | `senha123` | Gerenciar Livros (Adicionar/Editar) e Autores. |
| **Visitante** | *(Vazio)* | *(Vazio)* | Apenas consulta, busca e visualização de dashboards. |

> **Nota:** Em um ambiente de produção real, estas credenciais seriam armazenadas de forma segura (hash) em banco de dados e gerenciadas via variáveis de ambiente.

---

## 📂 Estrutura de Dados

O sistema organiza os dados hierarquicamente na memória e salva automaticamente no arquivo `dados_biblioteca.json`. A estrutura segue a lógica de árvore:

```text
Servidor (Raiz)
 └── Bibliotecas (Lista)
     │
     └── Corredores (Lista dentro de cada Biblioteca)
           │
           └── Livros (Lista dentro de cada Corredor)
               ├── Nome
               ├── Autor
               └── Ano de Lançamento
```

---

## 🛡️ Tratamento de Erros e Segurança

* **Persistência Automática:** Qualquer alteração (CRUD) é salva imediatamente no disco, garantindo que dados não sejam perdidos ao fechar o programa.
* **Resiliência:** O sistema verifica se o arquivo JSON existe ou está corrompido ao iniciar. Se houver falha crítica, ele recria uma base de dados padrão automaticamente ou alerta o usuário sem travar.
* **Validação de Duplicidade:** Impede a criação de corredores com tags idênticas (ex: dois "Corredor A" na mesma biblioteca), mantendo a integridade dos dados.
* **Sanitização de Inputs:** Tratamento de strings (remoção de espaços extras, conversão para minúsculas) para garantir buscas precisas.
* **Feedback Visual:** Uso de balões (`st.balloons`), mensagens de sucesso/erro e `st.rerun` para garantir que a interface sempre reflita o estado atual do banco de dados.

---

## 📝 Próximos Passos (Roadmap)
- [ ] Implementar sistema de empréstimos (Status: Disponível/Emprestado).
- [ ] Migrar de JSON para banco de dados SQL (SQLite).
- [ ] Adicionar capas de livros (Upload de Imagens).