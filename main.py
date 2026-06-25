import psycopg2
import json
import matplotlib.pyplot as plt
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

console = Console()

# link de conexão com o Neon
URL_BANCO = "postgresql://neondb_owner:npg_fxPNbmTEM1k2@ep-tiny-tooth-atx2bv4k-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

def conectar():
    return psycopg2.connect(URL_BANCO)


def crud_autores():
    while True:
        console.print("\n[bold blue]--- Submenu: Gerenciar Autores ---[/bold blue]")
        console.print("1. Cadastrar Autor (Create)\n2. Listar Autores (Retrieve)\n3. Atualizar Autor (Update)\n4. Deletar Autor (Delete)\n5. Voltar ao Menu Principal")
        op = Prompt.ask("Escolha uma opção", choices=["1", "2", "3", "4", "5"])
        
        try:
            conn = conectar()
            cur = conn.cursor()
            
            if op == "1":
                nome = Prompt.ask("Nome do Novo Autor")
                nac = Prompt.ask("Nacionalidade")
                cur.execute("INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)", (nome, nac))
                conn.commit()
                console.print("[green]Autor cadastrado![/green]")
                
            elif op == "2":
                cur.execute("SELECT * FROM autores")
                autores = cur.fetchall()
                tabela = Table(title="Autores Cadastrados")
                tabela.add_column("ID", style="cyan")
                tabela.add_column("Nome")
                tabela.add_column("Nacionalidade")
                for a in autores:
                    tabela.add_row(str(a[0]), a[1], a[2])
                console.print(tabela)
                
            elif op == "3":
                id_aut = Prompt.ask("Digite o ID do autor que deseja atualizar")
                novo_nome = Prompt.ask("Novo Nome")
                nova_nac = Prompt.ask("Nova Nacionalidade")
                cur.execute("UPDATE autores SET nome = %s, nacionalidade = %s WHERE id = %s", (novo_nome, nova_nac, id_aut))
                conn.commit()
                console.print("[green]Autor atualizado com sucesso![/green]")
                
            elif op == "4":
                id_aut = Prompt.ask("Digite o ID do autor que deseja DELETAR")
                cur.execute("DELETE FROM autores WHERE id = %s", (id_aut,))
                conn.commit()
                console.print("[red]Autor deletado do sistema![/red]")
                
            elif op == "5":
                break
        except Exception as e:
            console.print(f"[red]Erro na operação: {e}[/red]")
        finally:
            cur.close()
            conn.close()


def crud_livros():
    while True:
        console.print("\n[bold green]--- Submenu: Gerenciar Livros ---[/bold green]")
        console.print("1. Cadastrar Livro (Create)\n2. Listar Livros (Retrieve)\n3. Atualizar Livro (Update)\n4. Deletar Livro (Delete)\n5. Voltar ao Menu Principal")
        op = Prompt.ask("Escolha uma opção", choices=["1", "2", "3", "4", "5"])
        
        try:
            conn = conectar()
            cur = conn.cursor()
            
            if op == "1":
                cur.execute("SELECT id, nome FROM autores")
                autores = cur.fetchall()
                if not autores:
                    console.print("[red]Erro: Cadastre um Autor primeiro na Opção 1![/red]")
                    continue
                
                opcoes = {str(a[0]): a[1] for a in autores}
                console.print("\n[yellow]Selecione um dos autores abaixo:[/yellow]")
                for id_aut, nome_aut in opcoes.items():
                    console.print(f"[{id_aut}] - {nome_aut}")
                
                # Exigência do Prompt.ask com choices
                autor_id = Prompt.ask("Escolha o ID do autor", choices=list(opcoes.keys()))
                
                titulo = Prompt.ask("Título do Livro")
                ano = Prompt.ask("Ano de Publicação")
                preco = Prompt.ask("Preço")
                
                cur.execute("INSERT INTO livros (titulo, ano_publicacao, preco, autor_id) VALUES (%s, %s, %s, %s)", 
                            (titulo, int(ano), float(preco), int(autor_id)))
                conn.commit()
                console.print("[green]Livro cadastrado com sucesso![/green]")
                
            elif op == "2":
                cur.execute("SELECT l.id, l.titulo, l.ano_publicacao, l.preco, a.nome FROM livros l JOIN autores a ON l.autor_id = a.id")
                livros = cur.fetchall()
                tabela = Table(title="Livros no Banco de Dados")
                tabela.add_column("ID", style="cyan")
                tabela.add_column("Título")
                tabela.add_column("Ano")
                tabela.add_column("Preço")
                tabela.add_column("Autor")
                for l in livros:
                    tabela.add_row(str(l[0]), l[1], str(l[2]), f"R$ {l[3]:.2f}", l[4])
                console.print(tabela)
                
            elif op == "3":
                id_livro = Prompt.ask("Digite o ID do livro que deseja atualizar")
                novo_tit = Prompt.ask("Novo Título")
                novo_preco = Prompt.ask("Novo Preço")
                cur.execute("UPDATE livros SET titulo = %s, preco = %s WHERE id = %s", (novo_tit, float(novo_preco), id_livro))
                conn.commit()
                console.print("[green]Livro atualizado![/green]")
                
            elif op == "4":
                id_livro = Prompt.ask("Digite o ID do livro que deseja DELETAR")
                cur.execute("DELETE FROM livros WHERE id = %s", (id_livro,))
                conn.commit()
                console.print("[red]Livro deletado![/red]")
                
            elif op == "5":
                break
        except Exception as e:
            console.print(f"[red]Erro na operação: {e}[/red]")
        finally:
            cur.close()
            conn.close()


def pesquisa_avancada():
    try:
        console.print("\n[bold yellow]--- Pesquisa Avançada ---[/bold yellow]")
        termo = Prompt.ask("Digite parte do título para buscar")
        conn = conectar()
        cur = conn.cursor()
        cur.execute("SELECT l.id, l.titulo, l.ano_publicacao, l.preco, a.nome FROM livros l JOIN autores a ON l.autor_id = a.id WHERE l.titulo ILIKE %s AND l.preco > 0", (f'%{termo}%',))
        livros = cur.fetchall()
        
        tabela = Table(title="Resultados da Busca")
        tabela.add_column("ID")
        tabela.add_column("Título")
        tabela.add_column("Ano")
        tabela.add_column("Preço")
        tabela.add_column("Autor")
        for l in livros:
            tabela.add_row(str(l[0]), l[1], str(l[2]), f"R$ {l[3]:.2f}", l[4])
        console.print(tabela)
    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
    finally:
        cur.close()
        conn.close()


def gerar_grafico():
    try:
        conn = conectar()
        cur = conn.cursor()
        cur.execute("SELECT titulo, preco FROM livros")
        dados = cur.fetchall()
        
        if not dados:
            console.print("[yellow]Nenhum livro cadastrado para gerar o gráfico.[/yellow]")
            return
            
        titulos = [d[0] for d in dados]
        precos = [float(d[1]) for d in dados]
        
        plt.figure(figsize=(8, 5))
        plt.bar(titulos, precos, color="skyblue")
        plt.title("Comparativo de Preços de Livros")
        plt.xlabel("Livros")
        plt.ylabel("Preço (R$)")
        plt.xticks(rotation=15)
        plt.tight_layout()
        plt.show()
    except Exception as e:
        console.print(f"[red]Erro ao gerar gráfico: {e}[/red]")
    finally:
        cur.close()
        conn.close()


def fazer_backup():
    try:
        conn = conectar()
        cur = conn.cursor()
        cur.execute("SELECT * FROM livros")
        livros = cur.fetchall()
        
        lista_livros = []
        for l in livros:
            lista_livros.append({"id": l[0], "titulo": l[1], "ano_publicacao": l[2], "preco": float(l[3]), "autor_id": l[4]})
            
        with open("backup_livros.json", "w", encoding="utf-8") as f:
            json.dump(lista_livros, f, indent=4, ensure_ascii=False)
            
        console.print("[green]Backup 'backup_livros.json' gerado com sucesso![/green]")
    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
    finally:
        cur.close()
        conn.close()


def menu():
    while True:
        console.print("\n[bold magenta]=== SISTEMA DE GERENCIAMENTO DE LIVRARIA ===[/bold magenta]")
        console.print("1. CRUD Autores (Tabela Auxiliar)")
        console.print("2. CRUD Livros (Tabela Principal)")
        console.print("3. Pesquisa Avançada de Livros")
        console.print("4. Ver Gráfico Comparativo")
        console.print("5. Gerar Backup dos Dados (JSON)")
        console.print("6. Sair")
        
        op = Prompt.ask("Escolha uma opção", choices=["1","2","3","4","5","6"])
        
        if op == "1": crud_autores()
        elif op == "2": crud_livros()
        elif op == "3": pesquisa_avancada()
        elif op == "4": gerar_grafico()
        elif op == "5": fazer_backup()
        else: 
            console.print("[red]Saindo...[/red]")
            break

if __name__ == "__main__":
    menu()