# ARQUIVO: app.py
import streamlit as st
import pandas as pd
import time
# IMPORTANDO NOSSOS MÓDULOS NOVOS
from src.classes import Biblioteca, Corredor, Livro
from src.funcoes import (
    carregar_do_json, salvar_no_json, verificar_login, is_admin
)

# ==========================================
# 3. INICIALIZAÇÃO
# ==========================================

# Carrega sistema
if 'sistema' not in st.session_state:
    st.session_state.sistema = carregar_do_json()

# Inicializa variáveis de Login
if 'logado' not in st.session_state:
    st.session_state.logado = False
if 'usuario_atual' not in st.session_state:
    st.session_state.usuario_atual = ""

servidor = st.session_state.sistema

# ==========================================
# 4. INTERFACE
# ==========================================
st.set_page_config(page_title="Biblioteca Virtual", layout="wide")
st.title(f"Servidor: {servidor.nome}")
# st.caption(f"Arquivo de dados: {FICHEIRO_DADOS}")

# --- SIDEBAR COM LOGIN ---
with st.sidebar:
    st.header("Acesso ao Sistema")
    
    if not st.session_state.logado:
        # Modo Visitante (Login)
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        
        if st.button("Entrar"):
            if verificar_login(usuario, senha):
                st.session_state.logado = True
                st.session_state.usuario_atual = usuario
                st.success("Login realizado!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Dados incorretos.")

        st.info("Faça login para Adicionar ou Editar livros.")

    else:
        st.success(f"👤 {st.session_state.usuario_atual}")
        if is_admin():
            st.caption("👑 Acesso Mestre")
        
        if st.button("Sair"):
            st.session_state.logado = False
            st.session_state.usuario_atual = ""
            st.rerun()
    
    st.divider()
        
    # Lista Dinâmica de Opções
    # Todo mundo vê estas:
    opcoes = ["🏠 Painel",
              "🔎 Consultar",
              "📋 Lista Geral de Livros"]
    
    # Só logado vê estas:
    if st.session_state.logado:
        opcoes.append("⚙️ Gerenciar")
        
    opcao = st.radio("Menu", opcoes)

# ==========================================
# 5. TELAS
# ==========================================

# --- PAINEL ---
if opcao == "🏠 Painel":
    st.header("📊 Visão Geral")
    st.caption("Seja muito bem-vindo(a) a nossa biblioteca virtual! Esses são os dados atualmente do nosso servidor:")
    
    # Cálculos básicos
    total_livros = sum(len(c.livros) for b in servidor.bibliotecas for c in b.corredores)
    total_bibliotecas = len(servidor.bibliotecas)
    
    # Métricas no topo
    col1, col2 = st.columns(2)
    col1.metric("Total de Bibliotecas", total_bibliotecas)
    col2.metric("Total de Livros", total_livros)
    
    st.divider()
    
    # Dados do gráfico de bibliotecas
    dados_grafico_bib = []
    for b in servidor.bibliotecas:
        qtd = sum(len(c.livros) for c in b.corredores)
        dados_grafico_bib.append({"Biblioteca": b.nome, "Quantidade": qtd})
    
    # Dados do gráfico de autores
    lista_autores = []
    for b in servidor.bibliotecas:
        for c in b.corredores:
            for l in c.livros:
                lista_autores.append(l.autor)
    
    # Layout dos Gráficos
    graf_col1, graf_col2 = st.columns(2)
    
    with graf_col1:
        st.subheader("📚 Livros por Biblioteca")
        if dados_grafico_bib:
            df_bib = pd.DataFrame(dados_grafico_bib)
            # Gráfico de barras simples
            st.bar_chart(df_bib, x="Biblioteca", y="Quantidade", color="#4A90E2")
        else:
            st.info("Sem dados.")

    with graf_col2:
        st.subheader("✍️ Autores Mais Populares")
        if lista_autores:
            # Conta quantas vezes cada autor aparece
            df_autores = pd.DataFrame(lista_autores, columns=["Autor"])
            contagem = df_autores["Autor"].value_counts()
            # Gráfico de barras horizontal (automático do streamlit quando é contagem)
            st.bar_chart(contagem, color="#FF6F61")
        else:
            st.info("Sem dados.")

# --- CONSULTA ---
elif opcao == "🔎 Consultar":
    st.header("O que gostaria de consultar?")
    st.caption("Encontre os seus livros favoritos navegando pelas nossas bibliotecas!")

    search = st.text_input("Digite o nome do livro, autor ou ano:")

    if search:
        list_search = []

        # .strip() remove espaços inúteis no começo e fim
        # .lower() transforma em minúsculo
        resultado = search.strip().lower()
        
        # DEBUG: Mostra no terminal o que ele está procurando de verdade
        print(f"\n--- BUSCANDO POR: '{search}' ---")

        for biblioteca in servidor.bibliotecas:
            for corredor in biblioteca.corredores:
                for livro in corredor.livros:
                    
                    #Filtragem de resultados
                    search_nome = resultado in str(livro.nome).lower()
                    search_autor = resultado in str(livro.autor).lower()
                    search_lancamento = resultado in str(livro.lancamento).lower()

                    # DEBUG: Descomentar a linha abaixo se quiser ver livro por livro no terminal
                    # print(f"Checando: {livro.nome} | Termo encontrado? {search_nome}")

                    #Entrega da busca
                    if search_nome:
                        list_search.append({
                            "Livro": livro.nome,
                            "Local": f"{biblioteca.nome} no {corredor.tag}"
                        })
                    elif search_autor:
                        list_search.append({
                            "Autor": livro.autor,
                            "Livros": f"{livro.nome}"
                        })
                    elif search_lancamento:
                        list_search.append({
                            "Ano de lançamento": livro.lancamento,
                            "Livros": f"{livro.nome}"
                        })
        if list_search:
            if len(list_search) <= 1:
                st.success(f"Encontramos 1 resultado para sua pesquisa!")
            else:
                st.success(f"Encontramos {len(list_search)} resultados para sua pesquisa!")
            st.dataframe(pd.DataFrame(list_search), use_container_width=True)

        else:
            st.warning(f"Não encontramos nada com o termo: {search}")
    else:
        st.warning(f"Não encontramos nada com o termo: {search}")
        st.info("👆 Digite algo acima para começar a busca.")
    
    st.divider()
    
    st.subheader("Navegação Manual")
    # Seleção por lista dos nomes das bibliotecas para evitar erros de referência pelo objeto
    nomes_bibs = [b.nome for b in servidor.bibliotecas]
    nome_bib = st.selectbox("Biblioteca", nomes_bibs)
    # Busca do objeto biblioteca
    bib_obj = next(b for b in servidor.bibliotecas if b.nome == nome_bib)

    if bib_obj.corredores:
        nomes_corrs = [c.tag for c in bib_obj.corredores]
        nome_corr = st.selectbox("Corredor", nomes_corrs)
        
        # Busca objeto corredor 
        corr_obj = next(c for c in bib_obj.corredores if c.tag == nome_corr)
        
        st.divider()
        st.write(f"**Livros em {bib_obj.nome} - {corr_obj.tag}**")
        
        dados = [{
            "Livro": l.nome,
            "Autor": l.autor,
            "Lançamento": l.lancamento
            } for l in corr_obj.livros]
        
        if dados:
            st.dataframe(pd.DataFrame(dados), use_container_width=True)
        else:
            st.info("Corredor vazio.")
    else:
        st.warning("Biblioteca sem corredores.")

# --- LISTA GERAL DE LIVROS ---
elif opcao == "📋 Lista Geral de Livros":
    st.header("Tabela Geral de Livros")

    # HABILITAR CASO A LISTA EM JSON DOS LIVROS NÃO ATUALIZAR COM O PROGRAMA NO AR
    # if st.button("🔄 Atualizar Visualização"):
    #     st.rerun()
    
    
    lista_de_livros = []

    # Percorre os objetos
    for biblioteca in servidor.bibliotecas:
        for corredor in biblioteca.corredores:
            for livro in corredor.livros:
                # Monta o conteúdo da tabela
                dict_de_livros = {
                    "Biblioteca": biblioteca.nome,
                    "Corredor": corredor.tag,
                    "Livro": livro.nome,
                    "Autor": livro.autor,
                    "Lançamento": livro.lancamento
                }
                # Insere linha a linha na lista de livros
                lista_de_livros.append(dict_de_livros)

    # Mostra a tabela (apenas se tiver dados)
    if lista_de_livros:
        df = pd.DataFrame(lista_de_livros)
        
        # --- Botão de dowload ---
        st.dataframe(df, use_container_width=True)

        st.write("📥 **Exportar Dados**")
        # Converte o DataFrame para CSV (formato universal do Excel)
        csv = df.to_csv(index=False).encode('utf-8')
            
        st.download_button(
            label = "Baixar Excel (CSV)",
            data = csv,
            file_name = "relatorio_biblioteca.csv",
            mime = "text/csv",
            type = "primary"
        )
        st.caption("O arquivo baixado pode ser aberto no Excel.")
    else:
        st.info("Nenhum livro cadastrado.")

# --- GERENCIADOR (PROTEGIDO) ---
elif opcao == "⚙️ Gerenciar":
    # Trava de Segurança (caso dê algum bug e ele consiga ver a opção sem estar logado)
    if not st.session_state.logado:
        st.error("Acesso Negado. Faça login.")
        st.stop()

    st.header("⚙️ Editar ou Excluir Livros")
    
    # A aba "Infraestrutura" só funciona se for ADMIN, mas ela aparece para todos verem que existe
    tab_livros, tab_autores, tab_infra = st.tabs(["📚 Livros", "✍️ Autores", "🏗️ Infraestrutura"])

    # --- ABA 1: GERENCIAR LIVROS (ADICIONAR/EDITAR/EXCLUIR) ---
    with tab_livros:
        st.subheader("Gerenciar Livros")
        acao_livro = st.radio("Ação:", [
            "➕ Adicionar Novo", 
            "📝 Editar/Excluir Existente"
            ], horizontal=True)
        
        # Adicionar livro
        if acao_livro == "➕ Adicionar Novo":
            l_nome = st.text_input("Nome do Livro")
            l_autor = st.text_input("Nome do Autor")
            l_ano = st.text_input("Ano de Lançamento")
            
            if servidor.bibliotecas:
                bib_dest = st.selectbox("Biblioteca Destino", [b.nome for b in servidor.bibliotecas], key="add_bib")
                bib_obj = next(b for b in servidor.bibliotecas if b.nome == bib_dest)
                if bib_obj.corredores:
                    corr_dest = st.selectbox("Corredor Destino", [c.tag for c in bib_obj.corredores], key="add_corr")
                    corr_obj = next(c for c in bib_obj.corredores if c.tag == corr_dest)
                    
                    if st.button("Salvar Livro"):
                        if l_nome and l_autor:
                            Livro(l_nome, l_ano, l_autor, corr_obj)
                            salvar_no_json(servidor)
                            st.success("Livro Adicionado!")
                            st.balloons()
                            time.sleep(1)
                            st.rerun()
                        else: st.error("Preencha nome e autor.")
                else: st.warning("Biblioteca sem corredores.")
            else: st.warning("Nenhuma biblioteca cadastrada.")
            
        # Editar/Excluir livro
        else:
            if servidor.bibliotecas:
                # Hierarquia de Seleção
                bib_edit = st.selectbox("Biblioteca", [b.nome for b in servidor.bibliotecas], key="edit_bib")
                bib_obj = next(b for b in servidor.bibliotecas if b.nome == bib_edit)
                if bib_obj.corredores:
                    corr_edit = st.selectbox("Corredor", [c.tag for c in bib_obj.corredores], key="edit_corr")
                    corr_obj = next(c for c in bib_obj.corredores if c.tag == corr_edit)
                    if corr_obj.livros:
                        l_sel = st.selectbox("Livro", [l.nome for l in corr_obj.livros], key="edit_livro")
                        l_obj = next(l for l in corr_obj.livros if l.nome == l_sel)
                        
                        st.divider()

                        col_e1, col_e2 = st.columns(2)
                        novo_name = col_e1.text_input("Editar Nome", l_obj.nome)
                        novo_autor = col_e1.text_input("Editar Autor", l_obj.autor)
                        novo_ano = col_e1.text_input("Editar Ano", l_obj.lancamento)
                        
                        if col_e1.button("💾 Salvar Alterações"):
                            l_obj.nome = novo_name
                            l_obj.autor = novo_autor
                            l_obj.lancamento = novo_ano
                            salvar_no_json(servidor)
                            st.success("Atualizado!")
                            st.balloons()
                            time.sleep(1)
                            st.rerun()
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        if col_e2.button("🗑️ EXCLUIR LIVRO", type="primary"):
                            corr_obj.livros.remove(l_obj)
                            salvar_no_json(servidor)
                            st.warning("Livro excluído.")
                            time.sleep(1)
                            st.rerun()
                    else: st.info("Corredor vazio.")
                else: st.info("Sem corredores.")
            else: st.info("Sistema vazio.")

    # --- ABA 2: GERENCIAR AUTORES ---
    with tab_autores:
        st.subheader("Gestão de Autores")
        st.info("⚠️ Cuidado: Alterações aqui afetam TODOS os livros deste autor em todas as bibliotecas.")
        
        # 1. Mapear todos os autores únicos no sistema
        todos_autores = set()
        for b in servidor.bibliotecas:
            for c in b.corredores:
                for l in c.livros:
                    todos_autores.add(l.autor)
        
        if todos_autores:
            autor_alvo = st.selectbox("Selecione o Autor", sorted(list(todos_autores)))
            
            col_a1, col_a2 = st.columns(2)
            
            # Renomear
            with col_a1:
                st.markdown("#### ✏️ Renomear Autor")
                # Value com o valor antigo do autor
                novo_nome_autor = st.text_input("Novo nome para o autor:", value = autor_alvo)
                if st.button("Aplicar Renomeação"):
                    contador = 0
                    for b in servidor.bibliotecas:
                        for c in b.corredores:
                            for l in c.livros:
                                if l.autor == autor_alvo:
                                    l.autor = novo_nome_autor
                                    contador += 1
                    salvar_no_json(servidor)
                    st.success(f"Autor atualizado em {contador} livros!")
                    time.sleep(1)
                    st.rerun()
            
            # Excluir autor
            with col_a2:
                st.markdown("#### 🗑️ Excluir Obras do Autor")
                st.write("Isso apagará **TODOS** os livros deste autor do sistema.")
                if st.button("Confirmar Exclusão em Massa", type="primary"):
                    removidos = 0
                    for b in servidor.bibliotecas:
                        for c in b.corredores:
                            # Cria uma nova lista mantendo apenas quem NÃO é o autor alvo
                            livros_iniciais = len(c.livros)
                            c.livros = [l for l in c.livros if l.autor != autor_alvo]
                            removidos += (livros_iniciais - len(c.livros))
                    
                    salvar_no_json(servidor)
                    st.warning(f"Foram removidos {removidos} livros de {autor_alvo}.")
                    time.sleep(1)
                    st.rerun()
        else:
            st.info("Nenhum autor cadastrado no sistema.")

    # --- ABA 3: INFRAESTRUTURA (SOMENTE ADMIN) ---
    with tab_infra:
        st.subheader("Gestão de Bibliotecas e Corredores")
        
        if not is_admin():
            st.error("🔒 Acesso Restrito ao Administrador (Mestre)")
        else:
            tipo_infra = st.radio("Gerenciar:", ["🏛️ Bibliotecas", "🛣️ Corredores"], horizontal=True)
            
            # --- GERENCIAR BIBLIOTECAS ---
            if tipo_infra == "🏛️ Bibliotecas":
                st.divider()
                col_b1, col_b2 = st.columns(2)
                
                # Criar biblioteca
                with col_b1:
                    st.markdown("#### ➕ Nova Biblioteca")
                    nova_bib_nome = st.text_input("Nome da Nova Biblioteca")
                    if st.button("Criar Biblioteca"):
                        if nova_bib_nome:
                            Biblioteca(nova_bib_nome, servidor)
                            salvar_no_json(servidor)
                            st.success("Criada!")
                            time.sleep(1)
                            st.rerun()
                
                # Editar e excluir bibliotecas
                with col_b2:
                    st.markdown("#### ⚙️ Editar Existente")
                    if servidor.bibliotecas:
                        bib_alvo_nome = st.selectbox("Selecione a Biblioteca", [b.nome for b in servidor.bibliotecas], key="sel_bib_edit")
                        bib_alvo = next(b for b in servidor.bibliotecas if b.nome == bib_alvo_nome)
                        
                        novo_nome_bib = st.text_input("Editar Nome", value=bib_alvo.nome, key="ren_bib")
                        
                        col_edit1, col_edit2 = st.columns(2)
                        if col_edit1.button("Salvar Nome", key="btn_ren_bib"):
                            bib_alvo.nome = novo_nome_bib
                            salvar_no_json(servidor)
                            st.success("Renomeado!")
                            time.sleep(1)
                            st.rerun()
                            
                        if col_edit2.button("🗑️ Excluir", type="primary", key="btn_del_bib"):
                            servidor.bibliotecas.remove(bib_alvo)
                            salvar_no_json(servidor)
                            st.warning("Biblioteca excluída!")
                            time.sleep(1)
                            st.rerun()
                    else: st.info("Nenhuma biblioteca para editar.")

            # --- GERENCIAR CORREDORES ---
            else: 
                st.divider()

                # Primeiro seleciona a biblioteca pai
                if servidor.bibliotecas:
                    pai = st.selectbox("Biblioteca Pai", [b.nome for b in servidor.bibliotecas])
                    pai_obj = next(b for b in servidor.bibliotecas if b.nome == pai)
                    
                    col1, col2 = st.columns(2)
                    
                    # --- CRIAR CORREDOR ---
                    with col1:
                        novo = st.text_input("Novo Corredor")
                        if st.button("Criar Corredor"):
                            # O strip() limpa espaços extras
                            nome_limpo = novo.strip()
                            
                            if nome_limpo:
                                # Verifica se já existe o corredor nessa biblioteca
                                ja_existe = any(c.tag.lower() == nome_limpo.lower() for c in pai_obj.corredores)
                                
                                if ja_existe:
                                    st.error(f"O corredor '{nome_limpo}' já existe nesta biblioteca!")
                                else:
                                    # 3. Se não existe, cria
                                    Corredor(nome_limpo, pai_obj)
                                    salvar_no_json(servidor)
                                    st.success(f"Corredor '{nome_limpo}' criado!")
                                    time.sleep(1)
                                    st.rerun()
                            else:
                                st.warning("O nome não pode estar vazio.")

                    # --- EDITAR / EXCLUIR CORREDOR ---
                    with col2:
                        if pai_obj.corredores:
                            alvo = st.selectbox("Editar", [c.tag for c in pai_obj.corredores])
                            obj = next(c for c in pai_obj.corredores if c.tag == alvo)
                            
                            edit = st.text_input("Tag", obj.tag, key="ren_cor")
                            
                            col_b1, col_b2 = st.columns(2)
                            
                            if col_b1.button("Renomear Corredor"):
                                # Valida se já existe na renomeação!
                                nome_edit_limpo = edit.strip()
                                
                                # Verifica se está tentando renomear para um nome que já é de outro corredor (ignora se o nome for igual ao dele mesmo)
                                ja_existe_edit = any(c.tag.lower() == nome_edit_limpo.lower() for c in pai_obj.corredores if c != obj)
                                
                                if ja_existe_edit:
                                    st.error("Já existe outro corredor com esse nome!")
                                else:
                                    obj.tag = nome_edit_limpo
                                    salvar_no_json(servidor)
                                    st.success("Renomeado!")
                                    time.sleep(1)
                                    st.rerun()
                                    
                            if col_b2.button("Deletar Corredor", type="primary"):
                                pai_obj.corredores.remove(obj)
                                salvar_no_json(servidor)
                                st.warning("Apagado!")
                                time.sleep(1)
                                st.rerun()
                        else: st.info("Vazio")
                else: st.warning("Crie biblioteca antes")