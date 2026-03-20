import pandas as pd
import glob
import os
import sys
import gc
import zipfile

# --- CONFIGURAÇÃO ---
COLUNAS_SEGURANCA = [
    'NU_ANO_CENSO', 'CO_IES', 'NO_CURSO', 'TP_MODALIDADE_ENSINO', 
    'TP_REDE', 'QT_VG_TOTAL', 'QT_MAT', 'QT_ING', 'QT_CONC', 
    'SG_UF', 'CO_MUNICIPIO'
]

def unificacao_otimizada(pasta_arquivos):
    print("--- 1. DIAGNÓSTICO ---")
    
    # Busca arquivos
    padrao_busca = os.path.join(pasta_arquivos, "MICRODADOS*CURSOS*.csv")
    arquivos = sorted(glob.glob(padrao_busca))
    if not arquivos:
        padrao_busca = os.path.join(pasta_arquivos, "MICRODADOS*CURSOS*.CSV")
        arquivos = sorted(glob.glob(padrao_busca))
    
    print(f"Arquivos encontrados: {len(arquivos)}")
    if len(arquivos) == 0:
        print("ERRO: Nenhum arquivo encontrado.")
        return

    # --- 2. MAPEAMENTO DE COLUNAS ---
    print("\n--- 2. MAPEAMENTO DE COLUNAS ---")
    colunas_finais = None
    try:
        df_primeiro = pd.read_csv(arquivos[0], sep=';', encoding='latin1', nrows=0)
        df_ultimo = pd.read_csv(arquivos[-1], sep=';', encoding='latin1', nrows=0)
        colunas_finais = list(set(df_primeiro.columns).intersection(set(df_ultimo.columns)))
        
        print(f"Colunas em Comum: {len(colunas_finais)}")
        if len(colunas_finais) < 10:
            print("AVISO: Interseção baixa. Usando LISTA DE SEGURANÇA.")
            colunas_finais = COLUNAS_SEGURANCA
    except Exception as e:
        print(f"Erro no mapeamento: {e}")
        return

    # --- 3. PROCESSAMENTO INCREMENTAL ---
    print("\n--- 3. UNIFICAÇÃO (MODO BAIXO CONSUMO) ---")
    
    # Nome do arquivo temporário (gigante)
    arquivo_temp = 'serie_historica_temp.csv'
    # Nome do arquivo final (compactado)
    arquivo_zip = 'serie_historica_inep_2009_2024.zip'

    # Se o arquivo temp já existir de uma tentativa anterior, deleta
    if os.path.exists(arquivo_temp):
        os.remove(arquivo_temp)

    total_linhas_processadas = 0

    for i, arq in enumerate(arquivos):
        nome_arq = os.path.basename(arq)
        
        # Extração do Ano
        try:
            # Tenta pegar 4 dígitos do nome
            import re
            match = re.search(r'20\d{2}', nome_arq)
            ano = int(match.group(0)) if match else 0
        except:
            ano = 0

        print(f"[{i+1}/{len(arquivos)}] Processando: {nome_arq} (Ano {ano})... ", end='')
        sys.stdout.flush()
        
        try:
            # Lê o arquivo
            df_temp = pd.read_csv(arq, sep=';', encoding='latin1', 
                                usecols=lambda c: c in colunas_finais, 
                                low_memory=False)
            
            # Garante coluna de ANO
            if 'NU_ANO_CENSO' not in df_temp.columns:
                df_temp['NU_ANO_CENSO'] = ano
            
            # Limpeza básica de números
            cols_num = ['QT_VG_TOTAL', 'QT_MAT', 'QT_ING', 'QT_CONC']
            for col in cols_num:
                if col in df_temp.columns:
                    df_temp[col] = pd.to_numeric(df_temp[col], errors='coerce').fillna(0)

            # --- O SEGGREDO: ESCREVE NO DISCO IMEDIATAMENTE ---
            # Se for o primeiro arquivo (i=0), cria o arquivo e escreve o cabeçalho
            # Se forem os próximos, apenas adiciona (mode='a') sem cabeçalho
            if i == 0:
                df_temp.to_csv(arquivo_temp, index=False, sep=';', encoding='utf-8-sig', mode='w')
            else:
                df_temp.to_csv(arquivo_temp, index=False, sep=';', encoding='utf-8-sig', mode='a', header=False)
            
            linhas = len(df_temp)
            total_linhas_processadas += linhas
            print(f"OK (+{linhas} linhas)")

            # LIBERA MEMÓRIA IMEDIATAMENTE
            del df_temp
            gc.collect()

        except Exception as e:
            print(f"FALHA: {e}")

    # --- 4. COMPACTAÇÃO FINAL ---
    print(f"\nTotal de Linhas Unificadas: {total_linhas_processadas}")
    print("Compactando arquivo final (isso economiza gigabytes)...")
    
    try:
        # Cria o ZIP e adiciona o CSV gigante dentro dele
        with zipfile.ZipFile(arquivo_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(arquivo_temp, arcname='serie_historica_consolidada.csv')
        
        print(f"Arquivo ZIP criado com sucesso: {arquivo_zip}")
        
        # Remove o arquivo CSV gigante para liberar espaço no disco do usuário
        print("Removendo arquivo temporário não compactado...")
        os.remove(arquivo_temp)
        
    except Exception as e:
        print(f"Erro na compactação: {e}")
        print(f"Mas o arquivo CSV bruto '{arquivo_temp}' está salvo e seguro.")

    print("\n✅ PROCESSO CONCLUÍDO!")

# --- EXECUÇÃO ---
if __name__ == "__main__":
    unificacao_otimizada('.')
