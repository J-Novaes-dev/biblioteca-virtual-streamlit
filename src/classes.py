# ==========================================
# 1. CLASSES
# ==========================================
class Servidor:
    def __init__(self, nome):
        self.nome = nome
        self.bibliotecas = [] 
    
    def __repr__(self): 
        return self.nome

class Biblioteca:
    def __init__(self, nome, servidor):
        self.nome = nome
        self.corredores = []
        
        servidor.bibliotecas.append(self)
    
    def __repr__(self):
        return self.nome

class Corredor:
    def __init__(self, tag, biblioteca):
        self.tag = tag
        self.livros = []
        
        biblioteca.corredores.append(self)
    
    def __repr__(self):
        return self.tag

class Livro:
    def __init__(self, nome, lancamento, autor, corredor):
        self.nome = nome
        self.lancamento = lancamento
        self.autor = autor
        
        corredor.livros.append(self)
