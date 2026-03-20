import pandas as pd
import glob
import os
import re

def auditar_ies(pasta_alvo):
    print("--- INICIANDO AUDITORIA DE IES (2009-2024) ---")
    
    # 1. Busca Inteligente de Arquivos
    # Busca por *IES*.csv pega tanto "CADASTRO_IES" quanto "ED_SUP_IES"
    padroes = [
        os.path.join(pasta_alvo, "*IES*.csv"),
        os.path.join(pasta_alvo, "*IES*.CSV")
    ]
    
    arquivos = []
    for p in padroes:
        arquivos.extend(glob.glob(p))
    
    # Remove duplicatas e ordena
    arquivos = sorted(list(set(arquivos)))
    
    # Filtro extra para garantir que não pegue arquivos de auditoria antigos
    arquivos = [f for f in arquivos if "MICRODADOS" in os.path.basename(f)]

    if not arquivos:
        print("Nenhum arquivo de IES encontrado.")
        return

    print(f"Total de arquivos encontrados: {len(arquivos)}")
    print(f"Primeiro: {os.path.basename(arquivos[0])}")
    print(f"Último:   {os.path.basename(arquivos[-1])}")

    dados_arquivos = []
    todas_colunas_por_ano = {}

    # 2. Varredura
    for arquivo in arquivos:
        nome_arquivo = os.path.basename(arquivo)
        
        # Extrair ano (busca 4 dígitos no nome)
        match = re.search(r'20\d{2}', nome_arquivo)
        ano = int(match.group(0)) if match else 0
        
        tamanho_mb = os.path.getsize(arquivo) / (1024 * 1024)
        
        try:
            # Lê apenas cabeçalho
            df_head = pd.read_csv(arquivo, sep=';', encoding='latin1', nrows=0)
            colunas = list(df_head.columns)
            
            # Conta linhas (rápido)
            with open(arquivo, 'r', encoding='latin1', errors='ignore') as f:
                qtd_linhas = sum(1 for _ in f) - 1
            
            # Print de progresso
            print(f"Ano {ano}: {qtd_linhas} instituições identificadas.")

            dados_arquivos.append({
                'Ano': ano,
                'Arquivo': nome_arquivo,
                'Tamanho (MB)': round(tamanho_mb, 2),
                'Qtd_Linhas': qtd_linhas,
                'Qtd_Colunas': len(colunas)
            })
            
            todas_colunas_por_ano[ano] = colunas
            
        except Exception as e:
            print(f"Erro em {nome_arquivo}: {e}")

    # 3. Gerar Relatórios
    # Relatório de Volume
    df_resumo = pd.DataFrame(dados_arquivos).sort_values(by='Ano')
    print("\n=== RESUMO DE VOLUME (IES) ===")
    print(df_resumo[['Ano', 'Qtd_Linhas', 'Qtd_Colunas', 'Tamanho (MB)']].to_string(index=False))
    df_resumo.to_csv('auditoria_volume_IES.csv', index=False, sep=';')

    # Matriz de Colunas (Mudanças ao longo do tempo)
    todas_cols = set()
    for cols in todas_colunas_por_ano.values():
        todas_cols.update(cols)
    
    matriz = []
    anos = sorted(todas_colunas_por_ano.keys())
    
    for col in sorted(todas_cols):
        linha = {'Nome_Coluna': col}
        for ano in anos:
            linha[f'Ano_{ano}'] = col in todas_colunas_por_ano[ano]
        matriz.append(linha)
        
    df_matriz = pd.DataFrame(matriz)
    df_matriz.to_csv('matriz_colunas_IES.csv', index=False, sep=';')

    print("\n✅ Auditoria IES concluída!")
    print("Arquivos gerados: 'auditoria_volume_IES.csv' e 'matriz_colunas_IES.csv'")

if __name__ == "__main__":
    # CORREÇÃO AQUI: Chamei a função correta 'auditar_ies'
    auditar_ies('.')
