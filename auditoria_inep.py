import os
import glob
import re
import pandas as pd

def auditar_arquivos_censo(pasta_alvo, prefixo="CURSOS"):
    print(f"--- Iniciando Auditoria dos arquivos de {prefixo} ---")
    
    # Encontrar arquivos (ignorando case sensitivity da extensão)
    padrao = os.path.join(pasta_alvo, f"*{prefixo}*.CSV")
    arquivos = glob.glob(padrao) + glob.glob(padrao.lower())
    
    if not arquivos:
        print(f"Nenhum arquivo com '{prefixo}' encontrado.")
        return

    dados_arquivos = []
    todas_colunas_por_ano = {}

    for arquivo in sorted(arquivos):
        nome_arquivo = os.path.basename(arquivo)
        
        # Extrair o ano do nome do arquivo (ex: 2009)
        match = re.search(r'(\d{4})', nome_arquivo)
        ano = int(match.group(1)) if match else "Desconhecido"
        
        # Tamanho em MB
        tamanho_mb = os.path.getsize(arquivo) / (1024 * 1024)
        
        try:
            print(f"Lendo cabeçalho de {nome_arquivo}...")
            # Lê apenas a linha 0 (cabeçalho) para não estourar a memória
            df_head = pd.read_csv(arquivo, sep=';', encoding='latin1', nrows=0)
            colunas = list(df_head.columns)
            
            # Conta as linhas rapidamente (sem carregar o pandas)
            with open(arquivo, 'r', encoding='latin1', errors='ignore') as f:
                qtd_linhas = sum(1 for _ in f) - 1 # Subtrai o cabeçalho
                
            dados_arquivos.append({
                'Ano': ano,
                'Arquivo': nome_arquivo,
                'Tamanho (MB)': round(tamanho_mb, 1),
                'Qtd_Linhas': qtd_linhas,
                'Qtd_Colunas': len(colunas)
            })
            
            todas_colunas_por_ano[ano] = colunas
            
        except Exception as e:
            print(f"Erro ao processar {nome_arquivo}: {e}")

    # --- RELATÓRIO 1: EVOLUÇÃO DE VOLUME ---
    df_resumo = pd.DataFrame(dados_arquivos).sort_values(by='Ano')
    print("\n=== RELATÓRIO DE VOLUME E ESTRUTURA ===")
    print(df_resumo.to_string(index=False))
    df_resumo.to_csv(f'auditoria_volume_{prefixo}.csv', index=False, sep=';')

    # --- RELATÓRIO 2: MATRIZ DE COLUNAS (O QUE MUDOU?) ---
    # Cria uma lista com o nome de TODAS as colunas que já existiram na história
    todas_colunas_unicas = set()
    for colunas in todas_colunas_por_ano.values():
        todas_colunas_unicas.update(colunas)
        
    # Constrói a Matriz (Coluna vs Ano) -> True se existia, False se não
    matriz_colunas = []
    anos_ordenados = sorted(todas_colunas_por_ano.keys())
    
    for col in sorted(todas_colunas_unicas):
        linha = {'Nome_Coluna': col}
        for ano in anos_ordenados:
            linha[f'Ano_{ano}'] = col in todas_colunas_por_ano[ano]
        matriz_colunas.append(linha)
        
    df_matriz = pd.DataFrame(matriz_colunas)
    
    nome_arquivo_matriz = f'matriz_colunas_{prefixo}.csv'
    df_matriz.to_csv(nome_arquivo_matriz, index=False, sep=';')
    
    print(f"\n✅ Auditoria concluída!")
    print(f"-> Arquivo '{nome_arquivo_matriz}' gerado.")
    print("Abra este arquivo no Excel para ver exatamente quando cada coluna foi criada ou removida pelo INEP.")

# --- EXECUÇÃO ---
if __name__ == "__main__":
    # O '.' indica a pasta atual (onde o script está rodando)
    PASTA_COM_ARQUIVOS = '.' 
    
    # Vamos auditar os arquivos de CURSOS primeiro
    auditar_arquivos_censo(PASTA_COM_ARQUIVOS, prefixo="CURSOS")
    
    # Se quiser auditar os de IES, basta descomentar a linha abaixo:
    # auditar_arquivos_censo(PASTA_COM_ARQUIVOS, prefixo="IES")
