import pandas as pd
import glob
import os

def unificar_ies_completo(pasta_arquivos):
    print("--- UNIFICAÇÃO DE IES (INSTITUIÇÕES) 2009-2024 ---")
    
    # 1. Busca Inteligente (Pega os dois padrões de nome)
    padroes = [
        os.path.join(pasta_arquivos, "MICRODADOS*IES*.csv"),
        os.path.join(pasta_arquivos, "MICRODADOS*IES*.CSV")
    ]
    arquivos = []
    for p in padroes:
        arquivos.extend(glob.glob(p))
    
    # Remove duplicatas, arquivos de auditoria e ordena
    arquivos = sorted(list(set(arquivos)))
    arquivos = [f for f in arquivos if "auditoria" not in f and "matriz" not in f]
    
    if not arquivos:
        print("Nenhum arquivo de IES encontrado.")
        return

    print(f"Arquivos encontrados: {len(arquivos)}")

    # 2. Processamento
    dfs = []
    
    for arq in arquivos:
        nome_arq = os.path.basename(arq)
        
        # Extrair Ano
        try:
            import re
            match = re.search(r'20\d{2}', nome_arq)
            ano = int(match.group(0)) if match else 0
        except:
            ano = 0
            
        print(f"Lendo: {nome_arq} (Ano {ano})...", end=" ")
        
        try:
            # Lê o arquivo completo (são pequenos, sem problemas de memória)
            # low_memory=False para evitar warnings de tipos mistos
            df = pd.read_csv(arq, sep=';', encoding='latin1', low_memory=False)
            
            # Garante a coluna de Ano
            if 'NU_ANO_CENSO' not in df.columns:
                df['NU_ANO_CENSO'] = ano
            
            # Padronização Útil: TP_REDE (Pública/Privada)
            # Se a coluna TP_REDE não existir (anos antigos), tentamos criar baseada na Categoria Administrativa
            if 'TP_REDE' not in df.columns and 'TP_CATEGORIA_ADMINISTRATIVA' in df.columns:
                # Lógica aproximada do INEP: 1,2,3 = Pública | 4,5,6,7... = Privada
                df['TP_REDE'] = df['TP_CATEGORIA_ADMINISTRATIVA'].apply(lambda x: 1 if x <= 3 else 2)
            
            dfs.append(df)
            print(f"OK ({len(df)} IES)")
            
        except Exception as e:
            print(f"ERRO: {e}")

    # 3. Consolidação
    if not dfs:
        print("Nenhum dado processado.")
        return

    print("\nConsolidando tabelas...")
    # O concat do Pandas alinha as colunas automaticamente. 
    # Colunas que não existiam em 2009 (ex: IN_CONFESSIONAL) ficarão vazias (NaN) nesses anos.
    df_final = pd.concat(dfs, ignore_index=True)
    
    # 4. Salvamento
    nome_saida = 'serie_historica_ies_2009_2024.csv'
    print(f"Salvando {nome_saida}...")
    
    df_final.to_csv(nome_saida, index=False, sep=';', encoding='utf-8-sig')
    
    print(f"\n✅ SUCESSO!")
    print(f"Arquivo gerado: {nome_saida}")
    print(f"Total de Registros: {len(df_final)}")
    print(f"Total de Colunas: {len(df_final.columns)}")

if __name__ == "__main__":
    unificar_ies_completo('.')
