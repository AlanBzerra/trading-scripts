"""
┌─────────────────────────────────────────────────────────────┐
│  SINCRONIZAÇÃO COM GOOGLE DRIVE (Você já tem instalado!)    │
│  Sincroniza datos_iv_*.json e vix_real_time.json para G:\   │
└─────────────────────────────────────────────────────────────┘
"""

import os
import shutil
import time
import json
from pathlib import Path
from datetime import datetime

# =====================================================================
# CONFIGURAÇÕES
# =====================================================================

PASTA_LOCAL = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"
PASTA_GOOGLE_DRIVE = r"G:\trading-sync"  # Google Drive (já instalado!)

ATIVOS = ["ES", "MES", "NQ", "MNQ", "YM", "GC", "CL", "ZS", "ZW", "ZB", "ZN"]

# =====================================================================
# FUNÇÕES DE SINCRONIZAÇÃO
# =====================================================================

def criar_pasta_google_drive():
    """Cria pasta de sincronização no Google Drive se não existir"""
    try:
        Path(PASTA_GOOGLE_DRIVE).mkdir(parents=True, exist_ok=True)
        print(f"✅ Pasta Google Drive criada/verificada: {PASTA_GOOGLE_DRIVE}")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar pasta: {e}")
        return False


def sincronizar_iv_data():
    """Sincroniza todos os dados_iv_*.json para Google Drive"""
    sincronizados = 0
    
    for ativo in ATIVOS:
        arquivo_local = os.path.join(PASTA_LOCAL, f"dados_iv_{ativo}.json")
        arquivo_drive = os.path.join(PASTA_GOOGLE_DRIVE, f"dados_iv_{ativo}.json")
        
        if os.path.exists(arquivo_local):
            try:
                shutil.copy2(arquivo_local, arquivo_drive)
                sincronizados += 1
            except Exception as e:
                print(f"⚠️  Erro ao sincronizar {ativo}: {e}")
    
    return sincronizados


def sincronizar_vix_data():
    """Sincroniza vix_real_time.json para Google Drive"""
    arquivo_local = os.path.join(PASTA_LOCAL, "vix_real_time.json")
    arquivo_drive = os.path.join(PASTA_GOOGLE_DRIVE, "vix_real_time.json")
    
    if os.path.exists(arquivo_local):
        try:
            shutil.copy2(arquivo_local, arquivo_drive)
            return True
        except Exception as e:
            print(f"⚠️  Erro ao sincronizar VIX: {e}")
            return False
    
    return False


def sincronizar_gex_data():
    """Sincroniza GexData_*.csv para Google Drive"""
    pasta_gex = r"C:\GEX_Data"
    sincronizados = 0
    
    if os.path.exists(pasta_gex):
        for arquivo in os.listdir(pasta_gex):
            if arquivo.startswith("GexData_") and arquivo.endswith(".csv"):
                arquivo_local = os.path.join(pasta_gex, arquivo)
                arquivo_drive = os.path.join(PASTA_GOOGLE_DRIVE, arquivo)
                
                try:
                    shutil.copy2(arquivo_local, arquivo_drive)
                    sincronizados += 1
                except Exception as e:
                    print(f"⚠️  Erro ao sincronizar {arquivo}: {e}")
    
    return sincronizados


def exibir_status():
    """Exibe status dos arquivos sincronizados"""
    print("\n" + "="*60)
    print(f"📊 STATUS DE SINCRONIZAÇÃO - {datetime.now().strftime('%H:%M:%S')}")
    print("="*60)
    
    # Conta arquivos no Google Drive
    if os.path.exists(PASTA_GOOGLE_DRIVE):
        arquivos = os.listdir(PASTA_GOOGLE_DRIVE)
        iv_files = [f for f in arquivos if f.startswith("dados_iv_")]
        gex_files = [f for f in arquivos if f.startswith("GexData_")]
        vix_file = "vix_real_time.json" in arquivos
        
        print(f"\n📁 Pasta Google Drive: {PASTA_GOOGLE_DRIVE}")
        print(f"   ├─ IV Files: {len(iv_files)}/{len(ATIVOS)}")
        print(f"   ├─ GEX Files: {len(gex_files)}")
        print(f"   └─ VIX File: {'✅' if vix_file else '❌'}")
        
        # Exibe arquivo mais recente
        if arquivos:
            arquivo_recente = max(
                [os.path.join(PASTA_GOOGLE_DRIVE, f) for f in arquivos],
                key=os.path.getmtime
            )
            tempo_modificacao = datetime.fromtimestamp(os.path.getmtime(arquivo_recente))
            print(f"\n🔄 Última atualização: {tempo_modificacao.strftime('%H:%M:%S')}")
    else:
        print(f"⚠️  Pasta não encontrada: {PASTA_GOOGLE_DRIVE}")
    
    print("="*60 + "\n")


def sincronizar_tudo():
    """Sincroniza todos os dados (IV + VIX + GEX)"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Sincroniza IV
    iv_count = sincronizar_iv_data()
    
    # Sincroniza VIX
    vix_sync = sincronizar_vix_data()
    
    # Sincroniza GEX
    gex_count = sincronizar_gex_data()
    
    # Debug: exibe resultado
    if iv_count > 0 or vix_sync or gex_count > 0:
        print(f"[{timestamp}] ✅ Sincronizado: {iv_count} IV + {('1' if vix_sync else '0')} VIX + {gex_count} GEX")
    
    return iv_count, vix_sync, gex_count


# =====================================================================
# MAIN
# =====================================================================

def main():
    """Loop principal de sincronização"""
    
    print("\n" + "="*60)
    print("🔄 SINCRONIZADOR GOOGLE DRIVE")
    print("="*60)
    print(f"📂 Local: {PASTA_LOCAL}")
    print(f"☁️  Google Drive: {PASTA_GOOGLE_DRIVE}")
    print(f"⏱️  Frequência: A cada 60 segundos")
    print("="*60 + "\n")
    
    # Criar pasta se não existir
    if not criar_pasta_google_drive():
        print("❌ Não foi possível criar pasta no Google Drive!")
        return
    
    # Loop de sincronização
    contador_ciclos = 0
    
    try:
        while True:
            # Sincroniza
            sincronizar_tudo()
            
            # A cada 10 ciclos, exibe status completo
            contador_ciclos += 1
            if contador_ciclos % 10 == 0:
                exibir_status()
            
            # Aguarda 60 segundos (ajuste conforme necessário)
            time.sleep(60)
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Sincronização interrompida pelo usuário")
        exibir_status()
    
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        raise


if __name__ == "__main__":
    main()
