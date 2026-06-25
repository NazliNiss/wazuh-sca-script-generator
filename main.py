import json
import requests
import yaml
import os
from typing import Dict, List, Any


class GetResponseAndHandle:
    def __init__(self):
        url_windows = "https://raw.githubusercontent.com/wazuh/wazuh/refs/heads/main/ruleset/sca/windows/cis_win2025.yml"
        url_rhel = "https://raw.githubusercontent.com/wazuh/wazuh/refs/heads/main/ruleset/sca/rhel/10/cis_rhel10_linux.yml"
        url_debian = "https://raw.githubusercontent.com/wazuh/wazuh/refs/heads/main/ruleset/sca/debian/cis_debian12.yml"
        self.urls = [url_windows, url_rhel, url_debian]

    def get_raw_response_text(self, url):
        response = requests.get(url)
        response.raise_for_status()
        return response.text

    def get_yaml_data_from_url(self, url):
        raw_text = self.get_raw_response_text(url)
        return yaml.safe_load(raw_text)

    def get_checks(self, url):
        data = self.get_yaml_data_from_url(url)
        return data.get("checks", [])

    def handle_data(self):
        # Her URL için sonuçları tutacak dict
        results = {}

        wanted_compliances = {"pci_dss", "gdpr", "iso_27001", "soc_2", "hipaa"}

        for url in self.urls:
            print(f"Processing URL: {url}")
            checks = self.get_checks(url)

            def normalize_key(key):
                return key.lower().replace("-", "_")

            filtered_checks = []
            for check in checks:
                compliance_list = check.get("compliance", [])

                def matches_wanted(key):
                    norm_key = normalize_key(key)
                    return any(norm_key.startswith(wk) for wk in wanted_compliances)

                # Check'te istediğimiz keylerden en az biri var mı?
                if any(matches_wanted(list(c.keys())[0]) for c in compliance_list if isinstance(c, dict)):
                    # Sadece istediğimiz keylerle başlayanları compliance'ta bırak
                    filtered_compliance = [
                        c for c in compliance_list
                        if isinstance(c, dict) and matches_wanted(list(c.keys())[0])
                    ]
                    check["compliance"] = filtered_compliance
                    filtered_checks.append(check)

            # URL’ye ait listeyi results’a ekle
            results[url] = filtered_checks

        return results


class MakePromptAllResponses:
    def __init__(self):
        pass

    def determine_script_language_from_url(self, url: str) -> str:
        lower_url = url.lower()
        if "win2025" in lower_url:
            return "PowerShell"
        elif "rhel" in lower_url:
            return "Bash"
        elif "debian" in lower_url:
            return "Bash"

    def determine_os_type(self, script_language: str) -> str:
        if script_language.lower() == "powershell":
            return "Windows"
        else:
            return "Linux"

    def build_prompt_for_check(self, url: str, index: int, check: Dict[str, Any]) -> Dict[str, Any]:
        script_language = self.determine_script_language_from_url(url)

        # Check verisini okunaklı sunmak için JSON’a çeviriyoruz
        check_json = json.dumps(check, ensure_ascii=False, indent=2)

        # Üretilecek script için yönlendirici bir prompt
        prompt = (
            f"Aşağıdaki Wazuh SCA kontrol tanımına göre, denetimi gerçekleştiren ve uygunsuzluğu tespit ederse düzeltmeyi idempotent bir şekilde uygulayan bir {script_language} script'i üret.\n"
            f"Kurallar:\n"
            f"- Sadece çalıştırılabilir {script_language} script içeriğini ver (açıklama metni koyma).\n"
            f"- Script idempotent olmalı (tekrar çalıştırıldığında güvenli).\n"
            f"- Her adımda hataları kontrol et ve anlamlı çıkış kodları kullan.\n"
            f"- Yapılandırma değişikliği gerekiyorsa önce mevcut durumu kontrol et, gerekirse uygula.\n"
            f"- Gerekli olduğunda yedek al.\n\n"
            f"SCA Kontrol Tanımı (JSON):\n{check_json}\n"
        )

        return {
            "url": url,
            "index": index,
            "os_type": self.determine_os_type(script_language),
            "script_language": script_language,
            "check_id": check.get("id"),
            "title": check.get("title"),
            "prompt": prompt,
        }


    def build_all_generation_prompts(self, all_results: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        prompts: List[Dict[str, Any]] = []
        for url, checks in all_results.items():
            for index, check in enumerate(checks):
                prompts.append(self.build_prompt_for_check(url, index, check))
        return prompts


class GenerateScriptCodeFromPrompts:
    def __init__(self, prompts: list):
        self.prompts = prompts
        self.api_key = "$YOUR_API_KEY"

    def send_single_prompt(self, prompt: str, model: str = "gemini-2.0-flash"):
        """
        Tek bir prompt'u Gemini API'ye gönderir.
        """
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

        payload = {
            "contents": [
                {"parts": [{"text": prompt['prompt']}]}
            ]
        }

        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": self.api_key
        }

        response = requests.post(url, headers=headers, json=payload)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API Hatası: {response.status_code} - {response.text}")

    def handle_prompts(self):
        """
        Prompt listesindeki her bir prompt'u tek tek gönderir ve sonuçları toplar.
        """
        results = []
        for prompt in self.prompts:
            try:
                response = self.send_single_prompt(prompt)
                # Gemini yanıtından metni çıkar
                text = (
                    response
                    .get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                results.append({
                    "prompt": prompt,
                    "generated_script": text
                })
            except Exception as e:
                results.append({
                    "prompt": prompt,
                    "error": str(e)
                })
        return results



def main():
    all_results = GetResponseAndHandle().handle_data()
    json_output = json.dumps(all_results, indent=2, ensure_ascii=False)
    print(json_output)  # n8n JSON olarak alacak
    #write the output to a file
    with open("sca_checks.json", "w", encoding="utf-8") as f:
        f.write(json_output)

    # all_results içindeki her bir öğe için prompt üret
    generation_prompts = MakePromptAllResponses().build_all_generation_prompts(all_results)

    gemini = GenerateScriptCodeFromPrompts(generation_prompts)
    output = gemini.handle_prompts()
    # Prompts'ları dosyaya kaydet (n8n bu dosyayı okuyup LLM'e gönderebilir)

if __name__ == "__main__":
    main()


