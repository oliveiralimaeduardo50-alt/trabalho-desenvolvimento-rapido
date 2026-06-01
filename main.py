import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import json

# ==========================================
# CONFIGURAÇÃO INICIAL DO BANCO DE DADOS
# ==========================================
def iniciar_banco_dados():
    # Cria a conexão com o banco local do trabalho
    conexao = sqlite3.connect("sistema_estacio.db")
    meu_cursor = conexao.cursor()

    # ESTA É A LINHA QUE ATIVA A TRAVA! Adicione ela aqui:
    meu_cursor.execute("PRAGMA foreign_keys = ON;")

    # Criando a tabela de Alunos
    meu_cursor.execute("""
        CREATE TABLE IF NOT EXISTS ALUNO (
            MATRICULA TEXT PRIMARY KEY,
            NOME TEXT NOT NULL,
            DT_NASCIMENTO TEXT NOT NULL
        )
    """)
    
    # Criando a tabela de Disciplinas
    meu_cursor.execute("""
        CREATE TABLE IF NOT EXISTS DISCIPLINA (
            ID TEXT PRIMARY KEY,
            NOME TEXT NOT NULL,
            TURNO TEXT NOT NULL,
            SALA TEXT NOT NULL,
            PROFESSOR TEXT NOT NULL
        )
    """)
    
    # Criando a tabela de Notas (fazendo o vínculo entre aluno e matéria)
    meu_cursor.execute("""
        CREATE TABLE IF NOT EXISTS NOTA (
            VALOR REAL NOT NULL,
            MATRICULA TEXT NOT NULL,
            DISCIPLINA_ID TEXT NOT NULL,
            PRIMARY KEY (MATRICULA, DISCIPLINA_ID),
            FOREIGN KEY (MATRICULA) REFERENCES ALUNO(MATRICULA),
            FOREIGN KEY (DISCIPLINA_ID) REFERENCES DISCIPLINA(ID)
        )
    """)
    
    conexao.commit()
    conexao.close()

# ==========================================
# SALVAR EM ARQUIVO TEXTO (FORMATO JSON)
# ==========================================
def salvar_backup_json():
    # Essa função cumpre o requisito de persistência em arquivo
    conn = sqlite3.connect("sistema_estacio.db")
    cursor = conn.cursor()
    
    dados_do_sistema = {}
    
    # Buscando tudo de Aluno
    cursor.execute("SELECT * FROM ALUNO")
    dados_do_sistema["ALUNO"] = [dict(zip(["MATRICULA", "NOME", "DT_NASCIMENTO"], row)) for row in cursor.fetchall()]
    
    # Buscando tudo de Disciplina
    cursor.execute("SELECT * FROM DISCIPLINA")
    dados_do_sistema["DISCIPLINA"] = [dict(zip(["ID", "NOME", "TURNO", "SALA", "PROFESSOR"], row)) for row in cursor.fetchall()]
    
    # Buscando tudo de Nota
    cursor.execute("SELECT * FROM NOTA")
    dados_do_sistema["NOTA"] = [dict(zip(["VALOR", "MATRICULA", "DISCIPLINA_ID"], row)) for row in cursor.fetchall()]
    
    conn.close()
    
    # Gravando no arquivo físico de texto
    with open("dados_sistema.json", "w", encoding="utf-8") as arquivo:
        json.dump(dados_do_sistema, arquivo, indent=4, ensure_ascii=False)


# ==========================================
# INTERFACE GRÁFICA DO APP (TKINTER)
# ==========================================
class AppCadastroEstacio:
    def __init__(self, janela_principal):
        self.root = janela_principal
        self.root.title("Sistema Acadêmico - Cadastro de Alunos")
        self.root.geometry("820x620")  # Corrigido aqui também!
        
        # Criação do painel de abas (guias do sistema)
        self.painel_abas = ttk.Notebook(janela_principal)
        self.painel_abas.pack(fill="both", expand=True)
        
        self.aba_aluno = ttk.Frame(self.painel_abas)
        self.aba_disciplina = ttk.Frame(self.painel_abas)
        self.aba_nota = ttk.Frame(self.painel_abas)
        
        self.painel_abas.add(self.aba_aluno, text="Alunos")
        self.painel_abas.add(self.aba_disciplina, text="Disciplinas")
        self.painel_abas.add(self.aba_nota, text="Notas")
        
        # Inicializa o layout de cada aba
        self.montar_aba_alunos()
        self.montar_aba_disciplinas()
        self.montar_aba_notas()

    # --- GERENCIAR ABA ALUNOS ---
    def montar_aba_alunos(self):
        bloco_campos = ttk.LabelFrame(self.aba_aluno, text=" Formulário do Aluno ")
        bloco_campos.pack(fill="x", padx=12, pady=12)
        
        ttk.Label(bloco_campos, text="Matrícula:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
        self.campo_mat_aluno = ttk.Entry(bloco_campos)
        self.campo_mat_aluno.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Nome Completo:").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        self.campo_nome_aluno = ttk.Entry(bloco_campos, width=45)
        self.campo_nome_aluno.grid(row=1, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Data Nascimento:").grid(row=2, column=0, padx=6, pady=6, sticky="e")
        self.campo_nasc_aluno = ttk.Entry(bloco_campos)
        self.campo_nasc_aluno.grid(row=2, column=1, padx=6, pady=6, sticky="w")
        
        bloco_botoes = ttk.Frame(self.aba_aluno)
        bloco_botoes.pack(fill="x", padx=12, pady=6)
        
        ttk.Button(bloco_botoes, text="Inserir Novo", command=self.acao_inserir_aluno).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Salvar Alteração", command=self.acao_editar_aluno).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Remover", command=self.acao_deletar_aluno).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Atualizar Lista", command=self.atualizar_tabela_alunos).pack(side="left", padx=6)
        
        self.tabela_alunos = ttk.Treeview(self.aba_aluno, columns=("MAT", "NOM", "DAT"), show="headings")
        self.tabela_alunos.heading("MAT", text="Nº Matrícula")
        self.tabela_alunos.heading("NOM", text="Nome do Estudante")
        self.tabela_alunos.heading("DAT", text="Data de Nasc.")
        self.tabela_alunos.pack(fill="both", expand=True, padx=12, pady=12)
        self.tabela_alunos.bind("<<TreeviewSelect>>", self.evento_clique_aluno)
        
        self.atualizar_tabela_alunos()

    def acao_inserir_aluno(self):
        m = self.campo_mat_aluno.get()
        n = self.campo_nome_aluno.get()
        d = self.campo_nasc_aluno.get()
        if not m or not n or not d:
            messagebox.showwarning("Campos Vazios", "Por favor, digite todas as informações.")
            return
        try:
            c = sqlite3.connect("sistema_estacio.db")
            cur = c.cursor()
            cur.execute("INSERT INTO ALUNO (MATRICULA, NOME, DT_NASCIMENTO) VALUES (?, ?, ?)", (m, n, d))
            c.commit()
            c.close()
            salvar_backup_json()
            self.atualizar_tabela_alunos()
            self.limpar_caixas_aluno()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Essa matrícula já foi usada em outro aluno.")

    def acao_editar_aluno(self):
        m = self.campo_mat_aluno.get()
        n = self.campo_nome_aluno.get()
        d = self.campo_nasc_aluno.get()
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("UPDATE ALUNO SET NOME = ?, DT_NASCIMENTO = ? WHERE MATRICULA = ?", (n, d, m))
        c.commit()
        c.close()
        salvar_backup_json()
        self.atualizar_tabela_alunos()
        self.limpar_caixas_aluno()

    def acao_deletar_aluno(self):
        m = self.campo_mat_aluno.get()
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("DELETE FROM ALUNO WHERE MATRICULA = ?", (m,))
        c.commit()
        c.close()
        salvar_backup_json()
        self.atualizar_tabela_alunos()
        self.limpar_caixas_aluno()

    def atualizar_tabela_alunos(self):
        for item in self.tabela_alunos.get_children():
            self.tabela_alunos.delete(item)
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("SELECT * FROM ALUNO")
        for linha in cur.fetchall():
            self.tabela_alunos.insert("", "end", values=linha)
        c.close()

    def evento_clique_aluno(self, event):
        selecao = self.tabela_alunos.selection()
        if selecao:
            valores = self.tabela_alunos.item(selecao, "values")
            self.limpar_caixas_aluno()
            self.campo_mat_aluno.insert(0, valores[0])
            self.campo_nome_aluno.insert(0, valores[1])
            self.campo_nasc_aluno.insert(0, valores[2])

    def limpar_caixas_aluno(self):
        self.campo_mat_aluno.delete(0, tk.END)
        self.campo_nome_aluno.delete(0, tk.END)
        self.campo_nasc_aluno.delete(0, tk.END)


    # --- GERENCIAR ABA DISCIPLINAS ---
    def montar_aba_disciplinas(self):
        bloco_campos = ttk.LabelFrame(self.aba_disciplina, text=" Formulário da Disciplina ")
        bloco_campos.pack(fill="x", padx=12, pady=12)
        
        ttk.Label(bloco_campos, text="ID Código:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
        self.campo_id_disc = ttk.Entry(bloco_campos)
        self.campo_id_disc.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Nome Matéria:").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        self.campo_nome_disc = ttk.Entry(bloco_campos, width=45)
        self.campo_nome_disc.grid(row=1, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Turno:").grid(row=2, column=0, padx=6, pady=6, sticky="e")
        self.campo_turno_disc = ttk.Entry(bloco_campos)
        self.campo_turno_disc.grid(row=2, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Sala:").grid(row=3, column=0, padx=6, pady=6, sticky="e")
        self.campo_sala_disc = ttk.Entry(bloco_campos)
        self.campo_sala_disc.grid(row=3, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Professor(a):").grid(row=4, column=0, padx=6, pady=6, sticky="e")
        self.campo_prof_disc = ttk.Entry(bloco_campos, width=45)
        self.campo_prof_disc.grid(row=4, column=1, padx=6, pady=6, sticky="w")
        
        bloco_botoes = ttk.Frame(self.aba_disciplina)
        bloco_botoes.pack(fill="x", padx=12, pady=6)
        
        ttk.Button(bloco_botoes, text="Inserir Novo", command=self.acao_inserir_disciplina).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Salvar Alteração", command=self.acao_editar_disciplina).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Remover", command=self.acao_deletar_disciplina).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Atualizar Lista", command=self.atualizar_tabela_disciplinas).pack(side="left", padx=6)
        
        self.tabela_disciplinas = ttk.Treeview(self.aba_disciplina, columns=("ID", "NOM", "TUR", "SAL", "PRF"), show="headings")
        self.tabela_disciplinas.heading("ID", text="Cód. Disciplina")
        self.tabela_disciplinas.heading("NOM", text="Nome")
        self.tabela_disciplinas.heading("TUR", text="Turno")
        self.tabela_disciplinas.heading("SAL", text="Sala")
        self.tabela_disciplinas.heading("PRF", text="Professor(a)")
        self.tabela_disciplinas.pack(fill="both", expand=True, padx=12, pady=12)
        self.tabela_disciplinas.bind("<<TreeviewSelect>>", self.evento_clique_disciplina)
        
        self.atualizar_tabela_disciplinas()

    def acao_inserir_disciplina(self):
        i = self.campo_id_disc.get()
        n = self.campo_nome_disc.get()
        t = self.campo_turno_disc.get()
        s = self.campo_sala_disc.get()
        p = self.campo_prof_disc.get()
        if not i or not n or not t or not s or not p:
            messagebox.showwarning("Campos Vazios", "Preencha todos os campos da matéria.")
            return
        try:
            c = sqlite3.connect("sistema_estacio.db")
            cur = c.cursor()
            cur.execute("INSERT INTO DISCIPLINA (ID, NOME, TURNO, SALA, PROFESSOR) VALUES (?, ?, ?, ?, ?)", (i, n, t, s, p))
            c.commit()
            c.close()
            salvar_backup_json()
            self.atualizar_tabela_disciplinas()
            self.limpar_caixas_disciplina()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este ID de disciplina já existe.")

    def acao_editar_disciplina(self):
        i = self.campo_id_disc.get()
        n = self.campo_nome_disc.get()
        t = self.campo_turno_disc.get()
        s = self.campo_sala_disc.get()
        p = self.campo_prof_disc.get()
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("UPDATE DISCIPLINA SET NOME = ?, TURNO = ?, SALA = ?, PROFESSOR = ? WHERE ID = ?", (n, t, s, p, i))
        c.commit()
        c.close()
        salvar_backup_json()
        self.atualizar_tabela_disciplinas()
        self.limpar_caixas_disciplina()

    def acao_deletar_disciplina(self):
        i = self.campo_id_disc.get()
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("DELETE FROM DISCIPLINA WHERE ID = ?", (i,))
        c.commit()
        c.close()
        salvar_backup_json()
        self.atualizar_tabela_disciplinas()
        self.limpar_caixas_disciplina()

    def atualizar_tabela_disciplinas(self):
        for item in self.tabela_disciplinas.get_children():
            self.tabela_disciplinas.delete(item)
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("SELECT * FROM DISCIPLINA")
        for linha in cur.fetchall():
            self.tabela_disciplinas.insert("", "end", values=linha)
        c.close()

    def evento_clique_disciplina(self, event):
        selecao = self.tabela_disciplinas.selection()
        if selecao:
            valores = self.tabela_disciplinas.item(selecao, "values")
            self.limpar_caixas_disciplina()
            self.campo_id_disc.insert(0, valores[0])
            self.campo_nome_disc.insert(0, valores[1])
            self.campo_turno_disc.insert(0, valores[2])
            self.campo_sala_disc.insert(0, valores[3])
            self.campo_prof_disc.insert(0, valores[4])

    def limpar_caixas_disciplina(self):
        self.campo_id_disc.delete(0, tk.END)
        self.campo_nome_disc.delete(0, tk.END)
        self.campo_turno_disc.delete(0, tk.END)
        self.campo_sala_disc.scale_delete(0, tk.END) if hasattr(self.campo_sala_disc, 'scale_delete') else self.campo_sala_disc.delete(0, tk.END)
        self.campo_prof_disc.delete(0, tk.END)


    # --- GERENCIAR ABA NOTAS ---
    def montar_aba_notas(self):
        bloco_campos = ttk.LabelFrame(self.aba_nota, text=" Lançamento de Notas ")
        bloco_campos.pack(fill="x", padx=12, pady=12)
        
        ttk.Label(bloco_campos, text="Reg. Matrícula:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
        self.campo_nota_mat = ttk.Entry(bloco_campos)
        self.campo_nota_mat.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Cód. Disciplina:").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        self.campo_nota_disc_id = ttk.Entry(bloco_campos)
        self.campo_nota_disc_id.grid(row=1, column=1, padx=6, pady=6, sticky="w")
        
        ttk.Label(bloco_campos, text="Nota (0-10):").grid(row=2, column=0, padx=6, pady=6, sticky="e")
        self.campo_nota_valor = ttk.Entry(bloco_campos)
        self.campo_nota_valor.grid(row=2, column=1, padx=6, pady=6, sticky="w")
        
        bloco_botoes = ttk.Frame(self.aba_nota)
        bloco_botoes.pack(fill="x", padx=12, pady=6)
        
        ttk.Button(bloco_botoes, text="Lançar Nota", command=self.acao_inserir_nota).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Modificar Nota", command=self.acao_editar_nota).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Excluir Nota", command=self.acao_deletar_nota).pack(side="left", padx=6)
        ttk.Button(bloco_botoes, text="Listar Notas", command=self.atualizar_tabela_notas).pack(side="left", padx=6)
        
        self.tabela_notas = ttk.Treeview(self.aba_nota, columns=("VLR", "MAT", "DIS"), show="headings")
        self.tabela_notas.heading("VLR", text="Nota")
        self.tabela_notas.heading("MAT", text="Matrícula Aluno")
        self.tabela_notas.heading("DIS", text="ID da Matéria")
        self.tabela_notas.pack(fill="both", expand=True, padx=12, pady=12)
        self.tabela_notas.bind("<<TreeviewSelect>>", self.evento_clique_nota)
        
        self.atualizar_tabela_notas()

    def acao_inserir_nota(self):
        m = self.campo_nota_mat.get()
        d = self.campo_nota_disc_id.get()
        v = self.campo_nota_valor.get()
        if not m or not d or not v:
            messagebox.showwarning("Campos Vazios", "Preencha a matrícula, o ID da matéria e a nota.")
            return
        try:
            c = sqlite3.connect("sistema_estacio.db")
            cur = c.cursor()
            cur.execute("PRAGMA foreign_keys = ON;")
            cur.execute("INSERT INTO NOTA (VALOR, MATRICULA, DISCIPLINA_ID) VALUES (?, ?, ?)", (float(v), m, d))
            c.commit()
            c.close()
            salvar_backup_json()
            self.atualizar_tabela_notas()
            self.limpar_caixas_nota()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro de Vínculo", "Verifique se o Aluno e a Disciplina existem de verdade no sistema.")
        except ValueError:
            messagebox.showerror("Erro", "Insira apenas números com ponto (ex: 8.5) no campo nota.")

    def acao_editar_nota(self):
        m = self.campo_nota_mat.get()
        d = self.campo_nota_disc_id.get()
        v = self.campo_nota_valor.get()
        try:
            c = sqlite3.connect("sistema_estacio.db")
            cur = c.cursor()
            cur.execute("UPDATE NOTA SET VALOR = ? WHERE MATRICULA = ? AND DISCIPLINA_ID = ?", (float(v), m, d))
            c.commit()
            c.close()
            salvar_backup_json()
            self.atualizar_tabela_notas()
            self.limpar_caixas_nota()
        except ValueError:
            messagebox.showerror("Erro", "A nota precisa ser um valor numérico.")

    def acao_deletar_nota(self):
        m = self.campo_nota_mat.get()
        d = self.campo_nota_disc_id.get()
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("DELETE FROM NOTA WHERE MATRICULA = ? AND DISCIPLINA_ID = ?", (m, d))
        c.commit()
        c.close()
        salvar_backup_json()
        self.atualizar_tabela_notas()
        self.limpar_caixas_nota()

    def atualizar_tabela_notas(self):
        for item in self.tabela_notas.get_children():
            self.tabela_notas.delete(item)
        c = sqlite3.connect("sistema_estacio.db")
        cur = c.cursor()
        cur.execute("SELECT VALOR, MATRICULA, DISCIPLINA_ID FROM NOTA")
        for linha in cur.fetchall():
            self.tabela_notas.insert("", "end", values=linha)
        c.close()

    def evento_clique_nota(self, event):
        selecao = self.tabela_notas.selection()
        if selecao:
            valores = self.tabela_notas.item(selecao, "values")
            self.limpar_caixas_nota()
            self.campo_nota_valor.insert(0, valores[0])
            self.campo_nota_mat.insert(0, valores[1])
            self.campo_nota_disc_id.insert(0, valores[2])

    def limpar_caixas_nota(self):
        self.campo_nota_mat.delete(0, tk.END)
        self.campo_nota_disc_id.delete(0, tk.END)
        self.campo_nota_valor.delete(0, tk.END)


# ==========================================
# GATILHO DE EXECUÇÃO DO PROGRAMA
# ==========================================
if __name__ == "__main__":
    iniciar_banco_dados()  # Cria as tabelas do banco
    janela = tk.Tk()
    app = AppCadastroEstacio(janela)
    janela.mainloop()