import json
import os
import streamlit as st
from src.classes import Servidor, Biblioteca, Corredor, Livro

# --- CONFIGURAÇÃO INTELIGENTE DE CAMINHO ---
# Pega a pasta onde este arquivo está (src) e volta um nível (..) para achar a raiz
# O os.path é utilizado para traduzir os endereços para os sistemas (Windowns, Mac, Linux)
# O abspath pega o endereço completo
# O dirname é utilizado para voltar para o diretório anterior
PASTA_SRC = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_SRC)
CAMINHO_JSON = os.path.join(PASTA_RAIZ, "data", "dados_biblioteca.json")

# Garante que a pasta 'dados' exista
os.makedirs(os.path.join(PASTA_RAIZ, "data"), exist_ok=True)


# Definição de quem pode entrar
USUARIOS_PERMITIDOS = {
    "admin": "admin123",  # MESTRE (Pode tudo)
    "joao": "senha123",   # Bibliotecário (Não cria bibliotecas)
}

def verificar_login(usuario, senha):
    """Verifica se as credenciais batem com o dicionário."""
    if usuario in USUARIOS_PERMITIDOS:
        if USUARIOS_PERMITIDOS[usuario] == senha:
            return True
    return False

def is_admin():
    """Verifica se o usuário logado é o Mestre"""
    return st.session_state.usuario_atual == "admin"


# ==========================================
# 2. SISTEMA DE ARQUIVOS (JSON)
# ==========================================

def salvar_no_json(servidor):
    """
    Função responsável por ESCREVER os dados no disco.
    """
    print(f"\n--- INICIANDO PROCESSO DE SALVAR ---")
    print(f"Alvo: {CAMINHO_JSON}")
    
    dados_para_json = {
        "nome_servidor": servidor.nome,
        "bibliotecas": []
    }

    total_livros_contados = 0

    # Percorre os objetos REAIS da memória e monta o dicionário
    for bib in servidor.bibliotecas:
        bib_dict = {
            "nome": bib.nome,
            "corredores": []
        }
        for corr in bib.corredores:
            qtd_livros = len(corr.livros)
            total_livros_contados += qtd_livros
            
            # Debug visual no terminal
            print(f"   > {bib.nome} | {corr.tag}: {qtd_livros} livros encontrados.")
            
            corr_dict = {
                "tag": corr.tag,
                "livros": []
            }
            for livro in corr.livros:
                corr_dict["livros"].append({
                    "nome": livro.nome,
                    "autor": livro.autor,
                    "lançamento": livro.lancamento
                })
            bib_dict["corredores"].append(corr_dict)
        dados_para_json["bibliotecas"].append(bib_dict)

    print(f"--- TOTAL A GRAVAR: {total_livros_contados} LIVROS ---")

    try:
        with open(CAMINHO_JSON, "w", encoding="utf-8") as f:
            json.dump(dados_para_json, f, indent=4, ensure_ascii=False)
        print("--- SUCESSO: ARQUIVO ATUALIZADO ---\n")
        return True
    except Exception as e:
        print(f"--- ERRO CRÍTICO AO SALVAR: {e} ---")
        return False

def criar_dados_padrao():
    """
    Só deve ser chamada se o arquivo REALMENTE não existir.
    """
    print("--- ARQUIVO NÃO ENCONTRADO. CRIANDO BASE INICIAL... ---")
    s = Servidor('Jhonsons & Jhon')
    b1 = Biblioteca('Biblioteca UNEB', s)
    b2 = Biblioteca('Biblioteca Central', s)
    
    c1 = Corredor("Corredor 100", b1)
    c2 = Corredor("Corredor 101", b1)
    c3 = Corredor("Corredor 200", b2)
    
    Livro('Alice no País das Maravilhas', '1865', 'Lewis Carroll', c1)
    Livro('Harry Potter', '1997', 'J.K. Rowling', c1)
    Livro('1984', '1949', 'George Orwell', c3)
    
    # Chama a função de salvar que definimos logo acima
    salvar_no_json(s)
    return s

def carregar_do_json():
    """
    Lê o arquivo do disco. Se der erro, avisa e NÃO apaga nada.
    """
    print(f"--- TENTANDO LER DE: {CAMINHO_JSON} ---")
    
    # Se o arquivo não existe, aí sim criamos o padrão
    if not os.path.exists(CAMINHO_JSON):
        return criar_dados_padrao()

    try:
        with open(CAMINHO_JSON, "r", encoding="utf-8") as f:
            dados = json.load(f)
        
        s = Servidor(dados["nome_servidor"])
        
        for b_dados in dados["bibliotecas"]:
            nova_bib = Biblioteca(b_dados["nome"], s)
            for c_dados in b_dados["corredores"]:
                novo_corr = Corredor(c_dados["tag"], nova_bib)
                for l_dados in c_dados["livros"]:
                    # Usa .get para evitar crash, colocando valores padrões
                    nome = l_dados.get("nome", "Sem Título")
                    autor = l_dados.get("autor", "Desconhecido")
                    lancamento = l_dados.get("lançamento", l_dados.get("ano", "0000"))
                    
                    Livro(nome, lancamento, autor, novo_corr)
        
        print("--- DADOS CARREGADOS COM SUCESSO ---")
        return s
    
    except Exception as e:
        # TRAVA DE SEGURANÇA: Avisa o erro e para tudo
        st.error(f"ERRO GRAVE AO LER O JSON: {e}")
        st.warning("O sistema parou para evitar perda de dados. Verifique o arquivo JSON.")
        st.stop()
