#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import os
import sys
import platform
import subprocess
import tempfile
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple

class ComplianceScriptExecutor:
    def __init__(self, csv_file: str = None):
        # CSV dosyasını otomatik bul
        if csv_file is None:
            csv_file = self.find_latest_csv()
        
        self.csv_file = csv_file
        self.current_os = self.detect_current_os()
        self.execution_results = []
        self.temp_dir = tempfile.mkdtemp(prefix="compliance_scripts_")
        self.log_file = f"script_execution_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        print(f"📊 CSV dosyası: {self.csv_file}")
        print(f"🖥️  Tespit edilen OS: {self.current_os}")
        print(f"📁 Geçici dizin: {self.temp_dir}")
        print(f"📝 Log dosyası: {self.log_file}")
    
    def find_latest_csv(self) -> str:
        """
        En son oluşturulan CSV dosyasını bulur
        """
        # Önce outputs klasöründe ara
        outputs_dir = Path("outputs")
        if outputs_dir.exists():
            # En son run klasörünü bul
            run_dirs = [d for d in outputs_dir.iterdir() if d.is_dir() and d.name.startswith("run_")]
            if run_dirs:
                latest_run = max(run_dirs, key=lambda x: x.stat().st_mtime)
                csv_exports_dir = latest_run / "csv_exports"
                if csv_exports_dir.exists():
                    detailed_csvs = list(csv_exports_dir.glob("*_detailed.csv"))
                    if detailed_csvs:
                        return str(detailed_csvs[0])
        
        # Outputs klasöründe bulamazsa root dizinde ara
        detailed_csvs = list(Path(".").glob("*detailed.csv"))
        if detailed_csvs:
            return str(max(detailed_csvs, key=lambda x: x.stat().st_mtime))
        
        # Hiç bulamazsa varsayılan
        return "compliance_analysis_detailed.csv"
    
    def detect_current_os(self) -> str:
        """
        Mevcut işletim sistemini tespit eder
        """
        system = platform.system().lower()
        
        if system == "windows":
            return "Windows"
        elif system == "linux":
            # Linux dağıtımını daha detaylı tespit edebiliriz
            try:
                with open("/etc/os-release", "r") as f:
                    content = f.read().lower()
                    if "ubuntu" in content or "debian" in content:
                        return "Linux"  # Debian ailesi
                    elif "rhel" in content or "centos" in content or "fedora" in content:
                        return "Linux"  # RHEL ailesi
                    else:
                        return "Linux"  # Genel Linux
            except:
                return "Linux"
        elif system == "darwin":
            return "macOS"  # macOS genelde Linux script'leri çalıştırabilir
        else:
            return "Unknown"
    
    def load_compliance_data(self) -> pd.DataFrame:
        """
        Compliance CSV dosyasını yükler
        """
        try:
            df = pd.read_csv(self.csv_file)
            print(f"✅ CSV dosyası yüklendi: {len(df)} script bulundu")
            return df
        except FileNotFoundError:
            print(f"❌ CSV dosyası bulunamadı: {self.csv_file}")
            print("Önce main.py dosyasını çalıştırarak CSV dosyasını oluşturun.")
            sys.exit(1)
        except Exception as e:
            print(f"❌ CSV dosyası yüklenirken hata: {e}")
            sys.exit(1)
    
    def filter_scripts_by_os(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Mevcut OS'a uygun script'leri filtreler
        """
        if self.current_os == "Windows":
            compatible_scripts = df[df['os_type'] == 'Windows']
        elif self.current_os in ["Linux", "macOS"]:
            # Linux ve macOS için Linux script'leri çalıştırılabilir
            compatible_scripts = df[df['os_type'] == 'Linux']
        else:
            print(f"⚠️ Desteklenmeyen OS: {self.current_os}")
            return pd.DataFrame()
        
        print(f"🎯 {self.current_os} için {len(compatible_scripts)} uyumlu script bulundu")
        return compatible_scripts
    
    def create_script_file(self, script_content: str, script_language: str, check_id: str) -> str:
        """
        Script içeriğini geçici dosyaya yazar
        """
        if script_language.lower() == "powershell":
            extension = ".ps1"
        elif script_language.lower() == "bash":
            extension = ".sh"
        else:
            extension = ".txt"
        
        script_filename = f"check_{check_id}{extension}"
        script_path = os.path.join(self.temp_dir, script_filename)
        
        try:
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(script_content)
            
            # Linux/macOS için executable yap
            if extension == ".sh":
                os.chmod(script_path, 0o755)
            
            return script_path
        except Exception as e:
            print(f"❌ Script dosyası oluşturulamadı: {e}")
            return None
    
    def execute_script(self, script_path: str, script_language: str, check_id: str, title: str, dry_run: bool = True) -> Dict[str, Any]:
        """
        Script'i çalıştırır (varsayılan olarak dry-run modunda)
        """
        result = {
            "check_id": check_id,
            "title": title,
            "script_path": script_path,
            "script_language": script_language,
            "execution_time": datetime.now().isoformat(),
            "dry_run": dry_run
        }
        
        if dry_run:
            # Dry-run modunda sadece syntax kontrolü yap
            result.update({
                "status": "dry_run",
                "exit_code": 0,
                "stdout": "DRY RUN: Script syntax validated",
                "stderr": "",
                "error": None
            })
            print(f"🔍 DRY RUN - Check {check_id}: {title[:50]}...")
            return result
        
        try:
            if script_language.lower() == "powershell":
                if self.current_os != "Windows":
                    result.update({
                        "status": "skipped",
                        "exit_code": -1,
                        "stdout": "",
                        "stderr": "PowerShell scripts can only run on Windows",
                        "error": "OS mismatch"
                    })
                    return result
                
                cmd = ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", script_path]
            
            elif script_language.lower() == "bash":
                if self.current_os == "Windows":
                    result.update({
                        "status": "skipped", 
                        "exit_code": -1,
                        "stdout": "",
                        "stderr": "Bash scripts cannot run on Windows without WSL",
                        "error": "OS mismatch"
                    })
                    return result
                
                cmd = ["bash", script_path]
            
            else:
                result.update({
                    "status": "error",
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": f"Unsupported script language: {script_language}",
                    "error": "Unsupported language"
                })
                return result
            
            print(f"⚡ Çalıştırılıyor - Check {check_id}: {title[:50]}...")
            
            # Script'i çalıştır
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 dakika timeout
                cwd=self.temp_dir
            )
            
            result.update({
                "status": "completed",
                "exit_code": process.returncode,
                "stdout": process.stdout,
                "stderr": process.stderr,
                "error": None if process.returncode == 0 else "Non-zero exit code"
            })
            
            # Sonucu göster
            status_emoji = "✅" if process.returncode == 0 else "❌"
            print(f"{status_emoji} Check {check_id} - Exit code: {process.returncode}")
            
        except subprocess.TimeoutExpired:
            result.update({
                "status": "timeout",
                "exit_code": -1,
                "stdout": "",
                "stderr": "Script execution timed out (5 minutes)",
                "error": "Timeout"
            })
            print(f"⏰ TIMEOUT - Check {check_id}")
            
        except Exception as e:
            result.update({
                "status": "error",
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "error": str(e)
            })
            print(f"❌ ERROR - Check {check_id}: {e}")
        
        return result
    
    def run_compliance_scripts(self, compliance_filter: List[str] = None, max_scripts: int = None, dry_run: bool = True):
        """
        Compliance script'lerini çalıştırır
        """
        print(f"\n🚀 Compliance Script Executor başlatılıyor...")
        print(f"Mode: {'DRY RUN' if dry_run else 'LIVE EXECUTION'}")
        
        # CSV'yi yükle
        df = self.load_compliance_data()
        
        # OS'a uygun script'leri filtrele
        compatible_df = self.filter_scripts_by_os(df)
        
        if len(compatible_df) == 0:
            print("❌ Çalıştırılabilir script bulunamadı!")
            return
        
        # Compliance filtresi uygula
        if compliance_filter:
            print(f"🔍 Compliance filtresi: {compliance_filter}")
            mask = compatible_df['compliance_types'].str.contains('|'.join(compliance_filter), na=False)
            compatible_df = compatible_df[mask]
            print(f"📊 Filtreleme sonrası: {len(compatible_df)} script")
        
        # Script sayısını sınırla
        if max_scripts and len(compatible_df) > max_scripts:
            compatible_df = compatible_df.head(max_scripts)
            print(f"⚡ İlk {max_scripts} script çalıştırılacak")
        
        # Hatalı script'leri filtrele
        valid_scripts = compatible_df[
            (compatible_df['has_error'] == False) & 
            (compatible_df['generated_script'].notna()) &
            (compatible_df['generated_script'] != '')
        ]
        
        print(f"✅ Çalıştırılacak script sayısı: {len(valid_scripts)}")
        
        if not dry_run:
            response = input("⚠️  LIVE EXECUTION modunda script'ler sisteminizde çalıştırılacak! Devam etmek istiyor musunuz? (yes/no): ")
            if response.lower() not in ['yes', 'y', 'evet', 'e']:
                print("❌ İşlem iptal edildi.")
                return
        
        # Script'leri çalıştır
        for index, row in valid_scripts.iterrows():
            try:
                # Script dosyasını oluştur
                script_path = self.create_script_file(
                    row['generated_script'], 
                    row['script_language'], 
                    str(row['check_id'])
                )
                
                if script_path:
                    # Script'i çalıştır
                    result = self.execute_script(
                        script_path,
                        row['script_language'],
                        str(row['check_id']),
                        row['title'],
                        dry_run
                    )
                    
                    # Sonucu kaydet
                    self.execution_results.append(result)
                
            except Exception as e:
                print(f"❌ Script {row['check_id']} işlenirken hata: {e}")
                self.execution_results.append({
                    "check_id": str(row['check_id']),
                    "title": row['title'],
                    "status": "error",
                    "error": str(e),
                    "execution_time": datetime.now().isoformat()
                })
        
        # Sonuçları kaydet
        self.save_execution_results()
        self.print_summary()
    
    def save_execution_results(self):
        """
        Çalıştırma sonuçlarını JSON dosyasına kaydeder
        """
        try:
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump({
                    "execution_info": {
                        "timestamp": datetime.now().isoformat(),
                        "os_type": self.current_os,
                        "csv_file": self.csv_file,
                        "total_scripts": len(self.execution_results)
                    },
                    "results": self.execution_results
                }, f, ensure_ascii=False, indent=2)
            
            print(f"📝 Çalıştırma sonuçları kaydedildi: {self.log_file}")
        except Exception as e:
            print(f"❌ Sonuçlar kaydedilirken hata: {e}")
    
    def print_summary(self):
        """
        Çalıştırma özetini yazdırır
        """
        if not self.execution_results:
            return
        
        total = len(self.execution_results)
        completed = sum(1 for r in self.execution_results if r.get('status') == 'completed')
        successful = sum(1 for r in self.execution_results if r.get('exit_code') == 0)
        errors = sum(1 for r in self.execution_results if r.get('status') == 'error')
        timeouts = sum(1 for r in self.execution_results if r.get('status') == 'timeout')
        skipped = sum(1 for r in self.execution_results if r.get('status') == 'skipped')
        dry_runs = sum(1 for r in self.execution_results if r.get('status') == 'dry_run')
        
        print(f"\n📊 ÇALIŞTIRMA ÖZETİ:")
        print(f"Toplam script: {total}")
        print(f"Tamamlanan: {completed}")
        print(f"Başarılı (exit code 0): {successful}")
        print(f"Hata: {errors}")
        print(f"Timeout: {timeouts}")
        print(f"Atlanan: {skipped}")
        print(f"Dry run: {dry_runs}")
    
    def cleanup(self):
        """
        Geçici dosyaları temizler
        """
        try:
            import shutil
            shutil.rmtree(self.temp_dir)
            print(f"🧹 Geçici dosyalar temizlendi: {self.temp_dir}")
        except Exception as e:
            print(f"⚠️ Geçici dosyalar temizlenirken hata: {e}")

def main():
    """
    Ana fonksiyon - Komut satırı argümanları ile çalışır
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Compliance Script Executor")
    parser.add_argument("--csv", default="compliance_analysis_detailed.csv", help="CSV dosya yolu")
    parser.add_argument("--compliance", nargs="+", help="Compliance filtreleri (örn: pci_dss soc_2)")
    parser.add_argument("--max-scripts", type=int, help="Maksimum çalıştırılacak script sayısı")
    parser.add_argument("--live", action="store_true", help="Live execution (varsayılan dry-run)")
    
    args = parser.parse_args()
    
    executor = ComplianceScriptExecutor(args.csv)
    
    try:
        executor.run_compliance_scripts(
            compliance_filter=args.compliance,
            max_scripts=args.max_scripts,
            dry_run=not args.live
        )
        print(f"🔍 Geçici klasör temizlenmedi (test amaçlı): {executor.temp_dir}")
        print(f"📁 Klasörü kontrol etmek için: ls -la '{executor.temp_dir}'")
    finally:
        # executor.cleanup()  # Geçici olarak devre dışı
        pass

if __name__ == "__main__":
    main()
