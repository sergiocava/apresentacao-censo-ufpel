import pandas as pd
import zipfile

def diagnosticar_anos_problematicos(arquivo_zip):
    print(f"--- DIAGNÓSTICO DETALHADO: {arquivo_zip} ---")
    
    anos_alvo = [2013, 2020, 2023, 2024]
    
    try:
        # Carrega apenas o necessário para ser rápido
        print("Lendo arquivo consolidado (aguarde)...")
        cols = ['NU_ANO_CENSO', 'QT_MAT', 'TP_REDE']
        df = pd.read_csv(arquivo_zip, sep=';', compression='zip', usecols=cols)
        
        print(f"Arquivo carregado com sucesso. Total de linhas: {len(df):,}")
        
        for ano in anos_alvo:
            print(f"\n{'='*30}")
            print(f">>> ANÁLISE DO ANO {ano} <<<")
            
            df_ano = df[df['NU_ANO_CENSO'] == ano].copy()
            
            if df_ano.empty:
                print("ERRO CRÍTICO: Nenhuma linha encontrada para este ano no arquivo unificado!")
                continue
            
            # Estatísticas Básicas
            total_linhas = len(df_ano)
            soma_bruta_mat = df_ano['QT_MAT'].sum()
            
            print(f"1. Total de Cursos (Linhas): {total_linhas:,}")
            print(f"2. Soma BRUTA de Matrículas (QT_MAT): {soma_bruta_mat:,.0f}")
            
            # Análise de TP_REDE (Pode ser o culpado)
            print("\n3. Distribuição de TP_REDE (Códigos encontrados):")
            print(df_ano['TP_REDE'].value_counts(dropna=False))
            
            # Análise de Zeros e Nulos
            nulos_mat = df_ano['QT_MAT'].isna().sum()
            zeros_mat = (df_ano['QT_MAT'] == 0).sum()
            print(f"\n4. Qualidade de QT_MAT:")
            print(f"   - Valores Nulos (NaN): {nulos_mat}")
            print(f"   - Valores Zerados:     {zeros_mat}")
            
            if soma_bruta_mat == 0:
                print("   -> ALERTA: A soma de matrículas é ZERO. A coluna pode ter sido lida incorretamente.")
            elif soma_bruta_mat < 3000000:
                print("   -> ALERTA: A soma está suspeitamente baixa (< 3 Milhões).")
            else:
                print("   -> Soma parece coerente.")

    except Exception as e:
        print(f"Erro ao ler o arquivo: {e}")

if __name__ == "__main__":
    ARQUIVO = 'serie_historica_inep_2009_2024.zip'
    diagnosticar_anos_problematicos(ARQUIVO)
