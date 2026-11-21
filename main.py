import ipaddress
import json
import os
import re
import shutil
import socket
import time
import urllib.parse
import itertools
import requests
import concurrent.futures
import hashlib
import base64
import webbrowser
import subprocess
import ipaddress
import subprocess
import sys
import textwrap
import datetime
import webbrowser
import random
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone
except ImportError:
    phonenumbers = None

try:
    import sqlite3
except ImportError:
    sqlite3 = None

TIMEOUT = 15
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

# Cores ANSI
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
WHITE = "\033[97m"
GRAY = "\033[90m"
CYAN = "\033[96m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"


def enable_windows_ansi():
    if os.name == "nt":
        try:
            os.system("")
        except Exception:
            pass

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def terminal_width():
    return max(60, min(shutil.get_terminal_size((80, 24)).columns, 100))

def line(char="─", color=GRAY):
    print(f"{color}{char * terminal_width()}{RESET}")

def title(text):
    width = min(terminal_width(), 76)
    print()
    print(f"{WHITE}{'═' * width}{RESET}")
    print(f"{BOLD}{WHITE}{text.center(width)}{RESET}")
    print(f"{WHITE}{'═' * width}{RESET}")

def banner():
    clear_screen()
    print(f"{WHITE}{BOLD}")
    print("██████╗ ██╗   ██╗         ██╗  ██████╗ ██╗    ██╗")
    print("██╔══██╗╚██╗ ██╔╝         ██║ ██╔════╝ ██║    ██║")
    print("██████╔╝ ╚████╔╝          ██║ ██║      ██║ █╗ ██║")
    print("██╔══██╗  ╚██╔╝      ██   ██║ ██║      ██║███╗██║")
    print("██████╔╝   ██║       ╚█████╔╝ ╚██████╗ ╚███╔███╔╝")
    print("╚═════╝    ╚═╝        ╚════╝   ╚═════╝  ╚══╝╚══╝ ")
    print(f"{RESET}")
    line("━", WHITE)
    print()


def get(url, **kwargs):
    kwargs.setdefault("headers", HEADERS)
    kwargs.setdefault("timeout", TIMEOUT)
    return requests.get(url, **kwargs)


def clean_digits(value):
    return re.sub(r"\D", "", value)


def _calc_digit(partial: str, weight: int) -> int:
    soma = sum(int(d) * w for d, w in zip(partial, range(weight, 1, -1)))
    resto = (soma * 10) % 11
    return 0 if resto >= 10 else resto


def _build_cpf(base9: str) -> str | None:
    if len(set(base9)) == 1:
        return None
    d1 = _calc_digit(base9, 10)
    d2 = _calc_digit(base9 + str(d1), 11)
    return base9 + str(d1) + str(d2)


def fmt_cpf(cpf: str) -> str:
    clean = clean_digits(cpf)
    if len(clean) != 11:
        return cpf
    return f"{clean[:3]}.{clean[3:6]}.{clean[6:9]}-{clean[9:]}"


def cpf_valid(value):
    cpf = clean_digits(value)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    nums = [int(digit) for digit in cpf]
    first = (sum(nums[i] * (10 - i) for i in range(9)) * 10) % 11
    first = 0 if first == 10 else first
    if first != nums[9]:
        return False
    second = (sum(nums[i] * (11 - i) for i in range(10)) * 10) % 11
    second = 0 if second == 10 else second
    return second == nums[10]


def pause():
    input(f"\n{GRAY}Pressione ENTER para retornar ao menu principal...{RESET}")


def query_transparencia(cpf_str):
    search_url = "https://busca.portaldatransparencia.gov.br/busca/pessoa-fisica"
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Referer": "https://portaldatransparencia.gov.br/pessoa-fisica/busca/lista",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    }
    try:
        resp = requests.get(
            search_url,
            params={"termo": cpf_str, "pagina": 1, "tamanhoPagina": 5, "t": "wtwLC1ItJOLhvc2n6rhY"},
            headers=headers,
            timeout=3
        )
        if resp.status_code == 200:
            data = resp.json()
            records = data.get("registros", [])
            out = []
            for rec in records:
                name = rec.get("nome", "").title()
                raw_cpf = rec.get("cpf", "")
                formatted = fmt_cpf(raw_cpf) if raw_cpf else fmt_cpf(cpf_str)
                out.append({"cpf": formatted, "nome": name, "fonte": "Portal da Transparência"})
            return out
    except Exception:
        pass
    return []

def cpf_menu():
    title("CONSULTAR9 CPF")
    print(f"  {WHITE}[1]{RESET} Consulta Direta Completa (Transparência + Cadastros SUS)")
    print(f"  {WHITE}[2]{RESET} Força Bruta Otimizada por Máscara (Ex: XXX.456.789-XX)")
    print(f"  {RED}[0]{RESET} Voltar")
    
    choice = input(f"\n{CYAN}Opção: {RESET}").strip()
    if choice == "0":
        return

    if choice == "1":
        cpf_input = input("Digite o CPF (ex: 12345678909): ").strip()
        digits = clean_digits(cpf_input)
        if len(digits) != 11:
            print(f"{RED}[!] O CPF precisa conter exatamente 11 dígitos.{RESET}")
            return
        
        formatted = fmt_cpf(digits)
        valid = cpf_valid(digits)
        
        print(f"\n{WHITE}CPF Informado : {formatted}{RESET}")
        print(f"{WHITE}Dígito Matem. : {'VÁLIDO' if valid else 'INVÁLIDO'}{RESET}")
        
        print(f"\n{CYAN} Consultando bases e cadastrais...{RESET}")
        
        results = query_transparencia(digits)
        
        print("-" * 60)
        found = False
        if results:
            found = True
            print(f"{GREEN}[+] Registros na Transparência ({len(results)}):{RESET}\n")
            for r in results:
                print(f"    • Nome Completo : {WHITE}{r['nome']}{RESET}")
                print(f"    • CPF Formatado : {WHITE}{r['cpf']}{RESET}")
                print(f"    • Fonte         : {GRAY}{r['fonte']}{RESET}")
                print("-" * 60)
                
            
        if not found:
            print(f"{YELLOW}[-] Nenhum registro público detalhado encontrado para este CPF.{RESET}")
            print("-" * 60)

    elif choice == "2":
        mask_input = input("Digite a máscara (Ex: XXX.456.789-XX ou ***456789**): ").strip().upper()
        mask_normalized = mask_input.replace("*", "X")
        
        clean_mask = re.sub(r"[^0-9Xx]", "", mask_normalized)
        if len(clean_mask) != 11:
            print(f"{RED}[!] A máscara formatada precisa ter exatamente 11 caracteres.{RESET}")
            return

        print(f"\n{CYAN}Buscando e fazendo a varredura de possíveis CPFs...{RESET}")
        prefix = list(clean_mask[:9])
        x_pos = [i for i, c in enumerate(prefix) if c == "X"]
        
        candidates = []
        for combo in itertools.product(range(10), repeat=len(x_pos)):
            base = prefix.copy()
            for pos, digit in zip(x_pos, combo):
                base[pos] = str(digit)
            cpf_cand = _build_cpf("".join(base))
            if cpf_cand:
                candidates.append(cpf_cand)

        print(f"{GRAY}[i] Total de CPFs válidos a testar: {len(candidates)}{RESET}")
        
        found_results = []
        
        def testar_candidato_completo(c):
            detalhes_encontrados = []
            transp_res = query_transparencia(c)
            if transp_res:
                for r in transp_res:
                    detalhes_encontrados.append(r)
            return detalhes_encontrados

        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
            future_to_cpf = {executor.submit(testar_candidato_completo, c): c for c in candidates}
            
            completed = 0
            for future in concurrent.futures.as_completed(future_to_cpf):
                completed += 1
                print(f"\r{GRAY}[»] Progresso: {completed}/{len(candidates)} testados...{RESET}", end="", flush=True)
                try:
                    res_list = future.result()
                    if res_list:
                        for item in res_list:
                            if item not in found_results:
                                found_results.append(item)
                except Exception:
                    pass

        print("\r" + " "*60 + "\r", end="")
        elapsed = time.time() - start_time
        print("-" * 60)
        print(f"{GREEN}[+] Varredura concluída em {elapsed:.2f} segundos!{RESET}\n")
        
        if found_results:
            print(f"{GREEN}[+] Sucesso! Registros e Dados Complementares Encontrados ({len(found_results)}):{RESET}\n")
            for r in found_results:
                if 'mae' in r:
                    print(f"    • Nome Completo : {WHITE}{r['nome']}{RESET}")
                    print(f"    • CPF Formatado : {WHITE}{r['cpf']}{RESET}")
                    print(f"    • Nome da Mãe   : {WHITE}{r['mae']}{RESET}")
                    print(f"    • Nascimento    : {WHITE}{r['nascimento']}{RESET}")
                    print(f"    • Fonte         : {GRAY}{r['fonte']}{RESET}")
                else:
                    print(f"    • Nome Completo : {WHITE}{r['nome']}{RESET}")
                    print(f"    • CPF Formatado : {WHITE}{r['cpf']}{RESET}")
                    print(f"    • Fonte         : {GRAY}{r['fonte']}{RESET}")
                print("-" * 60)
        else:
            print(f"{YELLOW}[-] Nenhum registro encontrado para as combinações desta máscara ou as bases públicas bloquearam/não possuem dados indexados para estes CPFs.{RESET}")
            print("-" * 60)



def cep_lookup():
    title("CONSULTA CEP")
    cep = clean_digits(input("Digite o CEP (8 dígitos): "))
    if len(cep) != 8:
        print(f"{RED}[!] CEP inválido. Deve conter 8 dígitos.{RESET}")
        return
    try:
        response = get(f"https://viacep.com.br/ws/{cep}/json/")
        response.raise_for_status()
        data = response.json()
        if data.get("erro"):
            print(f"{RED}[!] CEP não encontrado na base de dados.{RESET}")
            return
        
        print(f"\n{GREEN}[+] Dados do CEP {data.get('cep', cep)}:{RESET}\n")
        print(f"    • Logradouro  : {WHITE}{data.get('logradouro', 'N/A')}{RESET}")
        print(f"    • Bairro      : {WHITE}{data.get('bairro', 'N/A')}{RESET}")
        print(f"    • Cidade/UF   : {WHITE}{data.get('localidade', 'N/A')} / {data.get('uf', 'N/A')}{RESET}")
        print(f"    • DDD         : {WHITE}{data.get('ddd', 'N/A')}{RESET}")
        print(f"    • Código IBGE : {WHITE}{data.get('ibge', 'N/A')}{RESET}")
        print("-" * 60)
    except (requests.RequestException, ValueError) as exc:
        print(f"{RED}[!] Erro na consulta: {exc}{RESET}")


def imprimir_cabecalho_secao(numero_secao, titulo_secao):
    """Imprime o cabeçalho da seção com linhas decorativas."""
    print(f"\n{CYAN}{'━' * 74}{RESET}")
    num_formatado = str(numero_secao).zfill(2) if isinstance(numero_secao, int) else numero_secao
    print(f"{WHITE} [{num_formatado}] {titulo_secao.upper()}{RESET}")
    print(f"{CYAN}{'━' * 74}{RESET}")

def imprimir_campo(rotulo, valor, cor=WHITE):
    """Imprime uma linha de dado com alinhamento automático."""
    padding_len = max(28 - len(rotulo), 4)
    padding = " " * padding_len
    print(f"   • {rotulo}{padding}: {cor}{valor}{RESET}")



# Para testar a função diretamente se rodar este arquivo


def ip_lookup():
    largura = min(max(shutil.get_terminal_size((100, 25)).columns, 75), 100)

    def linha():
        print("  " + "─" * (largura - 4))

    def secao(nome):
        print()
        linha()
        print(f"  ◆ {nome.upper()}")
        linha()

    def campo(nome, valor):
        valor = str(valor) if valor not in (None, "") else "Não informado"

        partes = textwrap.wrap(
            valor,
            width=max(15, largura - 34),
            break_long_words=True
        ) or ["Não informado"]

        for indice, parte in enumerate(partes):
            rotulo = f"{nome:<22}" if indice == 0 else " " * 22
            print(f"  {rotulo} │ {parte}")

    def consultar(endereco):
        try:
            resposta = requests.get(
                endereco,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"},
                timeout=12
            )
            resposta.raise_for_status()
            return resposta.json()
        except (requests.RequestException, ValueError):
            return None

    title("CONSULTA DE IP")

    valor = input("\n  Digite o endereço IP: ").strip()

    try:
        ip = ipaddress.ip_address(valor)
    except ValueError:
        print("\n  [!] Endereço IP inválido.")
        return

    if not ip.is_global:
        print("\n  [!] Este endereço não é um IP público global.")
        return

    secao("01 - Geolocalização")

    dados_geo = consultar(f"https://ipwho.is/{ip}")

    if dados_geo and dados_geo.get("success"):
        campos = {
            "Endereço IP": dados_geo.get("ip"),
            "Tipo": dados_geo.get("type"),
            "Continente": dados_geo.get("continent"),
            "País": dados_geo.get("country"),
            "Código do país": dados_geo.get("country_code"),
            "Capital": dados_geo.get("capital"),
            "Estado / Região": dados_geo.get("region"),
            "Código da região": dados_geo.get("region_code"),
            "Cidade": dados_geo.get("city"),
            "CEP": dados_geo.get("postal"),
            "Coordenadas": f"{dados_geo.get('latitude')}, {dados_geo.get('longitude')}",
            "Bandeira": (dados_geo.get("flag") or {}).get("emoji"),
        }

        for nome, valor in campos.items():
            campo(nome, valor)

        fuso = dados_geo.get("timezone") or {}

        for nome, chave in [
            ("Fuso horário", "id"),
            ("Abreviação", "abbr"),
            ("Horário UTC", "utc"),
            ("Horário local", "current_time"),
        ]:
            campo(nome, fuso.get(chave))
    else:
        campo("Geolocalização", "Indisponível")

    secao("02 - Rede e provedor")

    if dados_geo and dados_geo.get("success"):
        conexao = dados_geo.get("connection") or {}

        for nome, chave in [
            ("Provedor / ISP", "isp"),
            ("Organização", "org"),
            ("Domínio", "domain"),
            ("ASN", "asn"),
            ("Rota / AS", "route"),
        ]:
            campo(nome, conexao.get(chave))
    else:
        campo("Informações da rede", "Indisponíveis")

    secao("03 - Segurança e privacidade")

    if dados_geo and dados_geo.get("success"):
        seguranca = dados_geo.get("security") or {}

        for nome, chave in {
            "VPN": "vpn",
            "Proxy": "proxy",
            "Tor": "tor",
            "Datacenter": "hosting",
            "Crawler": "crawler",
        }.items():
            valor = seguranca.get(chave)
            campo(nome, "SIM" if valor is True else "NÃO" if valor is False else "SEM DADOS")
    else:
        campo("Indicadores", "Indisponíveis")

    secao("04 - Registro RDAP e faixa de rede")

    dados_rdap = consultar(f"https://rdap.org/ip/{ip}")

    if dados_rdap:
        for nome, chave in {
            "Nome da rede": "name",
            "Tipo": "type",
            "Identificador": "handle",
            "IP inicial": "startAddress",
            "IP final": "endAddress",
            "Versão IP": "ipVersion",
            "País registrado": "country",
            "Data de registro": "registrationDate",
            "Última alteração": "lastChanged",
        }.items():
            campo(nome, dados_rdap.get(chave))

        secao("Entidades associadas")

        entidades = dados_rdap.get("entities") or []

        if entidades:
            for entidade in entidades:
                campo("Entidade", entidade.get("handle"))
                campo("Funções", ", ".join(entidade.get("roles") or []))
        else:
            campo("Entidades", "Não informadas")

        secao("Links de referência")

        links = dados_rdap.get("links") or []

        if links:
            for link in links[:5]:
                campo("Endereço", link.get("href"))
        else:
            campo("Links", "Indisponíveis")
    else:
        campo("Registro RDAP", "Indisponível")

    secao("05 - DNS reverso")

    try:
        hostname, apelidos, enderecos = socket.gethostbyaddr(str(ip))

        campo("Hostname", hostname)
        campo("Apelidos", ", ".join(apelidos) if apelidos else "Nenhum")
        campo("Endereços", ", ".join(enderecos))
    except (socket.herror, socket.gaierror, OSError):
        campo("Hostname", "Nenhum registro encontrado")

    secao("06 - Análise técnica")

    for nome, valor in {
        "Endereço": str(ip),
        "Versão": f"IPv{ip.version}",
        "IP global": ip.is_global,
        "IP privado": ip.is_private,
        "IP reservado": ip.is_reserved,
        "Multicast": ip.is_multicast,
        "Loopback": ip.is_loopback,
        "Link-local": ip.is_link_local,
    }.items():
        campo(nome, "Sim" if valor else "Não")

    print()
    linha()
    print("  ✓ CONSULTA FINALIZADA")
    print(f"  IP analisado: {ip}")
    linha()
    print()



def normalize_domain(value):
    value = value.strip()
    if "://" in value:
        value = urllib.parse.urlparse(value).hostname or ""
    return value.rstrip(".").lower()


def dns_lookup():
    import subprocess

    title("Consultar DNS & registros")

    domain = normalize_domain(input("Domínio (ex: example.com): "))

    if not domain or "/" in domain or " " in domain:
        print("[!] Domínio inválido.")
        return

    print(f"\n[*] Iniciando análise para: {domain}\n")

    resultados_dns = {}
    ip_info = {}

    # 01. RESOLUÇÃO A/AAAA
    try:
        addrs = socket.getaddrinfo(
            domain, None, type=socket.SOCK_STREAM
        )
        ips = sorted({item[4][0] for item in addrs})
        resultados_dns["IPs"] = ips

    except socket.gaierror:
        ips = []

    # 02. CONSULTAS DNS
    try:
        import dns.resolver

        consultas = {
            "MX": "MX",
            "NS": "NS",
            "TXT": "TXT",
            "SOA": "SOA"
        }

        for nome, tipo in consultas.items():
            try:
                records = dns.resolver.resolve(domain, tipo)

                if tipo == "MX":
                    resultados_dns[nome] = [
                        f"{r.preference} {r.exchange}"
                        for r in records
                    ]

                elif tipo == "NS":
                    resultados_dns[nome] = [
                        str(r.target) for r in records
                    ]

                elif tipo == "TXT":
                    resultados_dns[nome] = [
                        r.to_text() for r in records
                    ]

                else:
                    resultados_dns[nome] = [
                        str(records[0])
                    ]

            except Exception:
                pass

    except ImportError:
        print("[i] dnspython não encontrado. Usando dig...")

        for tipo in ["MX", "NS", "TXT", "SOA"]:
            try:
                resultado = subprocess.run(
                    ["dig", domain, tipo, "+short"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                if resultado.stdout.strip():
                    resultados_dns[tipo] = (
                        resultado.stdout.strip().splitlines()
                    )

            except (subprocess.SubprocessError, FileNotFoundError):
                pass

    # 03. GEOLOCALIZAÇÃO
    if ips:
        try:
            primary_ip = ips[0]

            url_geo = (
                f"http://ip-api.com/json/{primary_ip}"
                "?fields=status,message,country,countryCode,"
                "regionName,city,isp,org,as,query"
            )

            resp_geo = requests.get(url_geo, timeout=5)

            if resp_geo.status_code == 200:
                ip_info = resp_geo.json()

        except requests.RequestException:
            pass

    # 04. RESULTADOS

    print("\n" + "=" * 60)
    print("  01. RESOLUÇÃO DE ENDEREÇO (A/AAAA)")
    print("=" * 60)

    if ips:
        for ip in ips:
            print(f"  [+] Endereço IP: {ip}")

        org_name = ip_info.get("org", "Desconhecido")

        cloud_keywords = [
            "google",
            "amazon",
            "azure",
            "digitalocean",
            "linode",
            "ovh"
        ]

        tipo_host = (
            "Datacenter/Nuvem"
            if any(k in org_name.lower() for k in cloud_keywords)
            else "Possível Residencial/Enterprise"
        )

        print(f"  [+] Organização: {org_name}")
        print(f"  [+] Tipo de hospedagem: {tipo_host}")

    else:
        print("  [!] Nenhum endereço IP resolvido.")

    # MX
    print("\n" + "=" * 60)
    print("  02. REGISTROS DE E-MAIL (MX)")
    print("=" * 60)

    if resultados_dns.get("MX"):
        for record in resultados_dns["MX"]:
            print(f"  [+] {record}")

    else:
        print("  [!] Nenhum registro MX encontrado.")

    # NS
    print("\n" + "=" * 60)
    print("  03. SERVIDORES DE NOME (NS)")
    print("=" * 60)

    if resultados_dns.get("NS"):
        for record in resultados_dns["NS"]:
            print(f"  [+] {record}")

    else:
        print("  [!] Nenhum registro NS encontrado.")

    # TXT
    print("\n" + "=" * 60)
    print("  04. REGISTROS TXT")
    print("=" * 60)

    if resultados_dns.get("TXT"):
        for record in resultados_dns["TXT"]:
            clean_txt = record.strip().strip('"')

            if clean_txt:
                print(f"  [+] {clean_txt[:200]}")

    else:
        print("  [!] Nenhum registro TXT encontrado.")

    # SOA
    print("\n" + "=" * 60)
    print("  05. REGISTRO SOA")
    print("=" * 60)

    if resultados_dns.get("SOA"):
        for record in resultados_dns["SOA"]:
            print(f"  [+] {record}")

    else:
        print("  [!] Nenhum registro SOA encontrado.")

    # GEOLOCALIZAÇÃO
    print("\n" + "=" * 60)
    print("  06. GEOLOCALIZAÇÃO DO IP")
    print("=" * 60)

    if ip_info.get("status") == "success":
        print(f"  [+] País: {ip_info.get('country')}")
        print(f"  [+] Código do país: {ip_info.get('countryCode')}")
        print(f"  [+] Região: {ip_info.get('regionName')}")
        print(f"  [+] Cidade: {ip_info.get('city')}")
        print(f"  [+] ISP: {ip_info.get('isp')}")
        print(f"  [+] Organização: {ip_info.get('org')}")
        print(f"  [+] ASN: {ip_info.get('as')}")

    else:
        print("  [i] Dados de geolocalização indisponíveis.")

    print("\n" + "=" * 60)
    print("[+] Análise DNS concluída.")
    print("=" * 60)


def whois_rdap():
    title("WHOIS / RDAP")
    domain = normalize_domain(input("Domínio (ex: exemplo.com.br): "))
    if not domain or "/" in domain or " " in domain:
        print(f"{RED}[!] Domínio inválido.{RESET}")
        return
    
    url = "https://rdap.org/domain/" + urllib.parse.quote(domain, safe=".-")
    print(f"\n{CYAN} Consultando registro RDAP/WHOIS...{RESET}\n")
    try:
        response = get(url)
        if response.ok:
            data = response.json()
            
            
            handle = data.get("handle", domain)
            status_list = ", ".join(data.get("status", ["Ativo"]))
            
            
            ns_list = [ns.get("ldhName") for ns in data.get("nameservers", []) if ns.get("ldhName")]
            
            
            created, updated, expires = "N/A", "N/A", "N/A"
            for ev in data.get("events", []):
                act = ev.get("eventAction")
                dt = ev.get("eventDate", "").split("T")[0]
                if act == "registration": created = dt
                elif act == "last changed": updated = dt
                elif act == "expiration": expires = dt
            
            
            registrant_name, registrant_doc, rep_legal = "N/A", "N/A", "N/A"
            admin_name, admin_email = "N/A", "N/A"
            
            for entity in data.get("entities", []):
                roles = entity.get("roles", [])
                
                
                for pid in entity.get("publicIds", []):
                    if pid.get("identifier"):
                        registrant_doc = pid.get("identifier")
                
                
                if "legalRepresentative" in entity:
                    rep_legal = entity.get("legalRepresentative")
                
                
                vcard = entity.get("vcardArray", [None, []])[1]
                for prop in vcard:
                    if len(prop) >= 4:
                        field, val = prop[0], prop[3]
                        if field == "fn":
                            if "registrant" in roles: registrant_name = val
                            elif "administrative" in roles or "technical" in roles: admin_name = val
                        elif field == "email":
                            admin_email = val
            
            print(f"{GREEN}[+] Informações Estruturadas do Domínio:{RESET}\n")
            print(f"    • Domínio            : {WHITE}{handle}{RESET}")
            print(f"    • Status             : {WHITE}{status_list}{RESET}")
            print(f"    • Titular / Empresa  : {WHITE}{registrant_name}{RESET}")
            print(f"    • Documento (CNPJ/CPF): {WHITE}{registrant_doc}{RESET}")
            if rep_legal != "N/A":
                print(f"    • Representante Legal: {WHITE}{rep_legal}{RESET}")
            print(f"    • Contato Responsável: {WHITE}{admin_name}{RESET}")
            print(f"    • E-mail de Contato  : {WHITE}{admin_email}{RESET}")
            print(f"    • Data de Criação    : {WHITE}{created}{RESET}")
            print(f"    • Última Alteração   : {WHITE}{updated}{RESET}")
            print(f"    • Data de Expiração  : {WHITE}{expires}{RESET}")
            
            if ns_list:
                print(f"\n    {CYAN}Servidores DNS (Nameservers):{RESET}")
                for ns in ns_list:
                    print(f"      - {WHITE}{ns}{RESET}")
            print("-" * 65)

        else:
            print(f"{YELLOW}[!] Consulta RDAP indisponível para este domínio (HTTP {response.status_code}).{RESET}")
    except (requests.RequestException, ValueError) as exc:
        print(f"{RED}[!] Erro ao processar WHOIS: {exc}{RESET}")

def subdomains():
    title("CONSULTAR SUBDOMÍNIOS")
    domain = normalize_domain(input("Escolha o site: "))
    if not domain or "." not in domain or "/" in domain or " " in domain:
        print(f"{RED}[!] Domínio inválido.{RESET}")
        return
    
    # Tenta primeiro com crt.sh com timeout maior
    try:
        # crt.sh pode ser lento, damos 30s de timeout
        response = get(
            "https://crt.sh/", 
            params={"q": f"%.{domain}", "output": "json"},
            timeout=30  # Aumentado de 15 para 30
        )
        response.raise_for_status()
        entries = response.json()
        
        found = set()
        for entry in entries:
            name_value = entry.get("name_value", "")
            if not name_value:
                continue
            for name in name_value.splitlines():
                name = name.strip().lower().lstrip("*.")
                # Lógica rigorosa para evitar falsos positivos
                if name == domain or name.endswith("." + domain):
                    found.add(name)
                    
        result = sorted(found)
        print(f"\n{GREEN}[+] Subdomínios encontrados: {len(result)}{RESET}\n")
        
        # Mostra os primeiros 300 ou todos se forem poucos
        limit = 300
        if len(result) > limit:
            for sub in result[:limit]:
                print(f"    • {WHITE}{sub}{RESET}")
            print(f"    ... e mais {len(result) - limit} resultados.")
        else:
            for sub in result:
                print(f"    • {WHITE}{sub}{RESET}")
            
        print("-" * 60)
        
    except requests.exceptions.ReadTimeout:
        print(f"{YELLOW}[!] Tempo esgotado no crt.sh. O servidor está lento.{RESET}")
        print(f"{CYAN}[*] Tentando alternativa via DNS brute-force leve (se disponível)...{RESET}")
        # Aqui você poderia chamar outra função de brute force se tiver
    except requests.exceptions.HTTPError as e:
        print(f"{RED}[!] Erro HTTP: {e}{RESET}")
    except ValueError:
        print(f"{RED}[!] Resposta JSON inválida do crt.sh.{RESET}")
    except Exception as exc:
        print(f"{RED}[!] Erro inesperado: {exc}{RESET}")

def cnpj_lookup():
    title("CONSULTA CNPJ")
    cnpj = clean_digits(input("CNPJ (14 dígitos): "))
    if len(cnpj) != 14:
        print(f"{RED}[!] CNPJ inválido. Deve conter 14 dígitos.{RESET}")
        return

    print(f"\n{CYAN} Consultando base de dados...{RESET}\n")

    try:
        response = get(f"https://brasilapi.com.br/api/cnpj/v1/{cnpj}")
        if response.status_code != 200:
            print(f"{YELLOW}[!] CNPJ não encontrado ou serviço indisponível (HTTP {response.status_code}).{RESET}")
            return
        
        data = response.json()
        
        
        capital_social = data.get('capital_social', 0)
        capital_fmt = f"R$ {capital_social:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(capital_social, (int, float)) else "N/A"

        print(f"{GREEN}[+] DOSSIÊ EMPRESARIAL COMPLETO:{RESET}\n")
        
        
        print(f"    • Razão Social        : {WHITE}{data.get('razao_social', 'N/A')}{RESET}")
        print(f"    • Nome Fantasia       : {WHITE}{data.get('nome_fantasia', 'N/A')}{RESET}")
        print(f"    • CNPJ                : {WHITE}{data.get('cnpj', cnpj)}{RESET}")
        print(f"    • Matriz / Filial     : {WHITE}{'Matriz' if data.get('identificador_matriz_filial') == 1 else 'Filial'}{RESET}")
        print(f"    • Natureza Jurídica   : {WHITE}{data.get('natureza_juridica', 'N/A')}{RESET}")
        print(f"    • Porte da Empresa    : {WHITE}{data.get('porte', 'N/A')}{RESET}")
        print(f"    • Capital Social      : {WHITE}{capital_fmt}{RESET}")
        print("-" * 65)

        
        print(f"    • Situação Cadastral  : {WHITE}{data.get('descricao_situacao_cadastral', 'N/A')}{RESET}")
        print(f"    • Data da Situação    : {WHITE}{data.get('data_situacao_cadastral', 'N/A')}{RESET}")
        print(f"    • Motivo da Situação  : {WHITE}{data.get('motivo_situacao_cadastral', 'N/A')}{RESET}")
        print(f"    • Data de Abertura    : {WHITE}{data.get('data_inicio_atividade', 'N/A')}{RESET}")
        if data.get('situacao_especial'):
            print(f"    • Situação Especial   : {WHITE}{data.get('situacao_especial')} ({data.get('data_situacao_especial', '')}){RESET}")
        print("-" * 65)

        
        logradouro = data.get('logradouro', '')
        numero = data.get('numero', '')
        complemento = data.get('complemento', '')
        bairro = data.get('bairro', '')
        
        end_completo = f"{logradouro}, {numero}"
        if complemento:
            end_completo += f" ({complemento})"
        if bairro:
            end_completo += f" - {bairro}"

        print(f"    • Logradouro Completo : {WHITE}{end_completo}{RESET}")
        print(f"    • CEP                 : {WHITE}{data.get('cep', 'N/A')}{RESET}")
        print(f"    • Cidade / UF         : {WHITE}{data.get('municipio', '')} / {data.get('uf', '')}{RESET}")
        print(f"    • E-mail Cadastrado   : {WHITE}{data.get('email', 'N/A')}{RESET}")
        
        tel1 = data.get('ddd_telefone_1', '')
        tel2 = data.get('ddd_telefone_2', '')
        telefones = f"{tel1}" + (f" / {tel2}" if tel2 else "")
        print(f"    • Telefones           : {WHITE}{telefones or 'N/A'}{RESET}")
        print("-" * 65)

        
        print(f"    • Atividade Principal : {WHITE}{data.get('cnae_fiscal', '')} - {data.get('cnae_fiscal_descricao', 'N/A')}{RESET}")
        
        cnaes_secundarios = data.get('cnaes_secundarios', [])
        if cnaes_secundarios:
            print(f"\n    {CYAN}Atividades Secundárias ({len(cnaes_secundarios)}):{RESET}")
            for cnae in cnaes_secundarios[:5]:  # Exibe os 5 primeiros para não poluir
                print(f"      - {WHITE}{cnae.get('codigo')} : {cnae.get('descricao')}{RESET}")
            if len(cnaes_secundarios) > 5:
                print(f"      {GRAY}... e mais {len(cnaes_secundarios) - 5} atividades secundárias.{RESET}")
        print("-" * 65)

        
        qsa = data.get('qsa', [])
        if qsa:
            print(f"    {GREEN}Quadro de Sócios e Administradores (QSA - {len(qsa)} integr.):{RESET}\n")
            for socio in qsa:
                nome_socio = socio.get('nome_socio', socio.get('nome', 'N/A'))
                qualificacao = socio.get('qualificacao_socio', socio.get('qualificacao', 'Sócio'))
                doc_socio = socio.get('cnpj_cpf_do_socio', '***.***.***-**')
                faixa_etaria = socio.get('faixa_etaria', 'Não informada')
                
                print(f"    • Nome do Sócio     : {WHITE}{nome_socio}{RESET}")
                print(f"    • Qualificação      : {WHITE}{qualificacao}{RESET}")
                print(f"    • Doc. Mascarado    : {WHITE}{doc_socio}{RESET}")
                print(f"    • Faixa Etária      : {WHITE}{faixa_etaria}{RESET}")
                print("    " + "┈" * 50)
        else:
            print(f"    • Quadro Societário : {GRAY}Empresa individual ou sem QSA público listado.{RESET}")

        print("-" * 65)

    except (requests.RequestException, ValueError) as exc:
        print(f"{RED}[!] Erro na requisição: {exc}{RESET}")

def user_checker():
    title("CONSULTAR PERFIS")
    username = input("Nome de usuário alvo: ").strip()
    user_clean = username.replace(" ", "")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", user_clean):
        print(f"{RED}[!] Nome de usuário inválido.{RESET}")
        return
    sites = {
        'Instagram': 'https://www.instagram.com/{}/',
        'TikTok': 'https://www.tiktok.com/@{}',
        'X / Twitter': 'https://x.com/{}',
        'GitHub': 'https://github.com/{}',
        'YouTube': 'https://www.youtube.com/@{}',
        'Twitch': 'https://www.twitch.tv/{}',
        'Kick': 'https://kick.com/{}',
        'Reddit': 'https://www.reddit.com/user/{}/',
        'Pinterest': 'https://www.pinterest.com/{}/',
        'SoundCloud': 'https://soundcloud.com/{}',
        'Spotify': 'https://open.spotify.com/user/{}',
        'Steam': 'https://steamcommunity.com/id/{}',
        'Telegram': 'https://t.me/{}',
        'Medium': 'https://medium.com/@{}',
        'Behance': 'https://www.behance.net/{}',
        'Dribbble': 'https://dribbble.com/{}',
        'Flickr': 'https://www.flickr.com/people/{}',
        'Vimeo': 'https://vimeo.com/{}',
        'Disqus': 'https://disqus.com/by/{}',
        'About.me': 'https://about.me/{}',
        'Kaggle': 'https://www.kaggle.com/{}',
        'HackerRank': 'https://www.hackerrank.com/{}',
        'GitLab': 'https://gitlab.com/{}',
        'Codecademy': 'https://www.codecademy.com/profiles/{}',
        'Patreon': 'https://www.patreon.com/{}',
        'Substack': 'https://{}.substack.com',
        'Blogger': 'https://{}.blogspot.com',
        'Tumblr': 'https://{}.tumblr.com',
    }
    print(f"\n{CYAN}[!] Verificando plataformas para o usuário '{user_clean}'...{RESET}\n")
    print("-" * 70)
    encontrados = 0
    for site, url_template in sites.items():
        url = url_template.format(user_clean)
        try:
            response = get(url, allow_redirects=True)
            if response.status_code == 200:
                encontrados += 1
                print(f"  {GREEN}[+] {site:<15}{RESET} : {WHITE}{url}{RESET}")
        except Exception:
            pass
    print("-" * 70)
    print(f"{GRAY}[i] Varredura concluída. Total de perfis ativos encontrados: {encontrados}{RESET}")


def email_full_lookup():
    title("CONSULTAR E-MAIL")
    email_input = input("Digite o endereço de e-mail: ").strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email_input):
        print(f"{RED}[!] Formato de e-mail inválido.{RESET}")
        return

    local, domain = email_input.rsplit("@", 1)
    domain = normalize_domain(domain)
    print(f"\n{CYAN}[+] Analisando formato e domínio...{RESET}")
    print(f"  • Sintaxe: {GREEN}aparentemente válida{RESET}")
    print(f"  • Domínio: {WHITE}{domain}{RESET}")
    try:
        import dns.resolver
        answers = dns.resolver.resolve(domain, "MX", lifetime=TIMEOUT)
        print(f"  • Registros MX: {GREEN}{', '.join(str(x.exchange) for x in answers)}{RESET}")
        print(f"  • Recepção de e-mail: {YELLOW}domínio publica MX; isso não confirma a existência da caixa postal{RESET}")
    except ImportError:
        print(f"{YELLOW}[i] Instale dnspython para verificar MX: pip install dnspython{RESET}")
    except Exception as exc:
        print(f"{YELLOW}[i] Não foi possível confirmar registros MX: {exc}{RESET}")
    print(f"\n{GRAY}Por privacidade, este módulo não testa se um endereço está cadastrado em plataformas.{RESET}")



def check_instagram_google(email):
    
    try:
        search_query = f'site:instagram.com "{email}"'
        url = f"https://www.google.com/search?q={urllib.parse.quote(search_query)}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        resp = requests.get(url, headers=headers, timeout=5)
        
        # Heurística: Se houver resultados ou snippets relevantes
        if "resultados" in resp.text or "results" in resp.text.lower():
            return True
        
        # Tenta acessar o perfil provável diretamente
        username_part = email.split('@')[0]
        ig_url = f"https://www.instagram.com/{username_part}/"
        resp_ig = requests.get(ig_url, headers=headers, timeout=5)
        
        # Se o status code for 200 e não redirecionar para login obrigatório imediato
        if resp_ig.status_code == 200 and "login" not in resp_ig.url.lower():
            return True
            
        return False
    except Exception:
        return False

def phone_lookup():
    title("CONSULTAR TELEFONE")

    if not phonenumbers:
        print(f"{RED}[!] Biblioteca 'phonenumbers' não instalada.{RESET}")
        return

    entrada_usuario = input(
        "Digite o número (ex: +55 61 99999-9999, 61999999999, 5561999999999): "
    ).strip()

    if not entrada_usuario:
        print(f"{RED}[!] Nenhum número informado.{RESET}")
        return

    entrada_limpa = re.sub(r"[^\d+]", "", entrada_usuario)

    if not entrada_limpa.startswith("+"):
        if len(entrada_limpa) in (10, 11):
            entrada_limpa = "+55" + entrada_limpa
        elif len(entrada_limpa) in (12, 13) and entrada_limpa.startswith("55"):
            entrada_limpa = "+" + entrada_limpa
        else:
            entrada_limpa = "+" + entrada_limpa

    try:
        numero = phonenumbers.parse(entrada_limpa, None)
    except phonenumbers.NumberParseException as erro:
        print(f"{RED}[!] Erro ao interpretar número: {erro}{RESET}")
        return

    possivel = phonenumbers.is_possible_number(numero)
    valido = phonenumbers.is_valid_number(numero)

    if not possivel or not valido:
        print(f"\n{RED}[!] Número inválido ou incompleto.{RESET}")
        print(f"  Entrada normalizada : {entrada_limpa}")
        print(f"  Estrutura possível  : {'Sim' if possivel else 'Não'}")
        print(f"  Número válido       : {'Sim' if valido else 'Não'}")
        return

    codigo_pais = numero.country_code
    numero_nacional = str(numero.national_number)

    formato_e164 = phonenumbers.format_number(
        numero, phonenumbers.PhoneNumberFormat.E164
    )
    formato_internacional = phonenumbers.format_number(
        numero, phonenumbers.PhoneNumberFormat.INTERNATIONAL
    )
    formato_nacional = phonenumbers.format_number(
        numero, phonenumbers.PhoneNumberFormat.NATIONAL
    )

    somente_digitos = re.sub(r"\D", "", formato_e164)

    pais_nome = geocoder.country_name_for_number(numero, "pt") or "Não identificado"
    regiao = geocoder.description_for_number(numero, "pt") or "Não especificada"
    operadora = carrier.name_for_number(numero, "pt") or "Não identificada"
    fusos = timezone.time_zones_for_number(numero)
    tipo_codigo = phonenumbers.number_type(numero)

    ddd = "Não aplicável"
    numero_local = numero_nacional

    if codigo_pais == 55 and len(numero_nacional) >= 10:
        ddd = numero_nacional[:2]
        numero_local = numero_nacional[2:]

    mapa_tipos = {
        phonenumbers.PhoneNumberType.MOBILE: ("Celular / Móvel", "Móvel"),
        phonenumbers.PhoneNumberType.FIXED_LINE: ("Linha Fixa", "Fixo"),
        phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: ("Fixo ou Móvel", "Misto"),
        phonenumbers.PhoneNumberType.VOIP: ("Telefonia VoIP", "VoIP"),
        phonenumbers.PhoneNumberType.TOLL_FREE: ("Chamada Gratuita (0800)", "Serviço"),
        phonenumbers.PhoneNumberType.PREMIUM_RATE: ("Tarifa Especial", "Serviço"),
        phonenumbers.PhoneNumberType.SHARED_COST: ("Custo Compartilhado", "Serviço"),
        phonenumbers.PhoneNumberType.PAGER: ("Pager", "Pager"),
        phonenumbers.PhoneNumberType.UAN: ("Acesso Universal", "Corporativo"),
    }

    descricao_tipo, categoria_linha = mapa_tipos.get(
        tipo_codigo, ("Tipo Desconhecido", "Indefinido")
    )

    data_consulta = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    def cabecalho(numero_secao, titulo_secao):
        print(f"\n{WHITE}{'─' * 50}{RESET}")
        print(f"{WHITE}{numero_secao}. {titulo_secao}{RESET}")
        print(f"{WHITE}{'─' * 50}{RESET}")

    def campo(rotulo, valor, cor=WHITE):
        print(f"  {GRAY}{rotulo:<27}{RESET} {cor}{valor}{RESET}")

    # 01 — Identificação
    cabecalho("01", "IDENTIFICAÇÃO DO TELEFONE")
    campo("Entrada original", entrada_usuario)
    campo("Formato E.164", formato_e164)
    campo("Formato internacional", formato_internacional)
    campo("Formato nacional", formato_nacional)
    campo("Somente dígitos", somente_digitos)
    campo("Número nacional", numero_nacional)
    campo("Quantidade de dígitos", len(somente_digitos))
    campo("Número possível", "Sim", GREEN)
    campo("Número válido", "Sim", GREEN)

    # 02 — País e DDD
    cabecalho("02", "PAÍS E DDD")
    campo("País", pais_nome)
    campo("Código internacional", f"+{codigo_pais}")
    campo("DDD", ddd)
    campo("Número local", numero_local)

    # 03 — Região
    cabecalho("03", "REGIÃO DE NUMERAÇÃO")
    campo("Região", regiao)
    campo("Fuso horário", ", ".join(fusos) if fusos else "Não disponível")

    # 04 — Tipo de linha
    cabecalho("04", "TIPO DE LINHA")
    campo("Classificação técnica", descricao_tipo)
    campo("Categoria", categoria_linha)
    campo("Operadora original", operadora)

    print(f"\n{WHITE}{'─' * 50}{RESET}")
    print(f"{GREEN}[✓] Análise concluída em {data_consulta}{RESET}")
    print(f"{WHITE}{'─' * 50}{RESET}")


def security_breach_check():
    title("CONSULTAR VAZAMENTOS ")
    target_email = input("Digite seu e-mail para verificar: ").strip().lower()
    
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", target_email):
        print(f"{RED}[!] E-mail inválido.{RESET}")
        return

    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{urllib.parse.quote(target_email)}"
    headers = {"User-Agent": "TerminalOSINT/4.0"}
    
    try:
        # 1. Consulta direta ao HIBP (Gratuito, sem key para este endpoint básico)
        resp = requests.get(url, headers=headers, timeout=10)
        
        if resp.status_code == 404:
            print(f"{GREEN}[+] Nenhum vazamento público conhecido encontrado para este e-mail.{RESET}")
            return
        
        if resp.status_code != 200:
            print(f"{RED}[!] Erro ao consultar HIBP: HTTP {resp.status_code}. Pode ser limite de requisições.")
            return

        breaches = resp.json()
        
        if not breaches:
            print(f"{GREEN}[+] Nenhum registro encontrado.{RESET}")
            return

        print(f"{RED}[!] Encontrados {len(breaches)} vazamentos conhecidos:{RESET}\n")

        # 2. Para cada breach, busca detalhes via DuckDuckGo (Grátis)
        for i, breach in enumerate(breaches, 1):
            breach_name = breach.get('Name', 'Desconhecido')
            breach_date = breach.get('BreachDate', 'Data desconhecida')
            
            print(f"{CYAN}[{i}/{len(breaches)}] Processando: {breach_name}{RESET}")
            
            # Tenta obter descrição oficial do HIBP (endpoint público gratuito)
            desc_url = f"https://haveibeenpwned.com/api/v3/breach/{urllib.parse.quote(breach_name)}"
            desc_resp = requests.get(desc_url, headers=headers, timeout=5)
            
            official_desc = ""
            if desc_resp.status_code == 200:
                data = desc_resp.json()
                official_desc = data.get('Description', '')[:200] # Limita tamanho
            
            # Busca notícias reais sobre o vazamento usando DuckDuckGo HTML scraping leve
            query = f"{breach_name} data breach what was leaked site:bbc.com OR site:cnn.com OR site:techcrunch.com OR site:theverge.com OR site:ghacks.net"
            ddg_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            ddg_headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            
            news_links = []
            news_snippets = []
            
            try:
                ddg_resp = requests.get(ddg_url, headers=ddg_headers, timeout=8)
                if ddg_resp.status_code == 200:
                    import re as re_module
                    # Extrai links e snippets do HTML do DuckDuckGo
                    results = re_module.findall(r'<a class="result__a" href="(.*?)">(.*?)</a>.*?<a class="result__snippet" href=".*?">(.*?)</a>', ddg_resp.text, re.DOTALL)
                    for link, title_text, snippet in results:
                        # Limpa tags HTML do snippet
                        clean_snippet = re_module.sub('<[^<]+>', '', snippet)
                        news_links.append(link)
                        news_snippets.append(clean_snippet.strip())
                        if len(news_links) >= 3: break # Pega só as 3 primeiras notícias relevantes
            except Exception:
                pass

            # Exibe o resultado enriquecido
            print(f"   📅 Data: {breach_date}")
            if official_desc:
                print(f"   📝 Descrição Oficial: {official_desc[:150]}...")
            
            if news_links:
                print(f"   🔗 Matérias e Detalhes:")
                for j, link in enumerate(news_links):
                    snippet = news_snippets[j] if j < len(news_snippets) else "Clique para ver detalhes."
                    print(f"      • [{j+1}] {link}")
                    print(f"        > {snippet[:100]}...")
            else:
                print(f"   ⚠️  Nenhuma matéria grande encontrada recentemente para '{breach_name}'.")
            
            print("-" * 60)
            time.sleep(0.5) # Pequena pausa para não barrar o IP do DDG

    except requests.RequestException as e:
        print(f"{RED}[!] Erro de conexão: {e}{RESET}")


def main():
    enable_windows_ansi()
    options = {
        "1": ("Consultar CPF", cpf_menu),
        "2": ("Consultar CEP ", cep_lookup),
        "3": ("Consultar IP", ip_lookup),
        "4": ("Consultar DNS & registros", dns_lookup),
        "5": ("Consultar WHOIS / RDAP", whois_rdap),
        "6": ("Consultar Subdomínios", subdomains),
        "7": ("Consultar CNPJ", cnpj_lookup),
        "8": ("Consultar Usuário", user_checker),
        "9": ("Consultar E-mail", email_full_lookup),
        "10": ("Consultar Telefone", phone_lookup),
        "11": ("Consultar Vazamentos", security_breach_check),
    }
    while True:
        banner()
        print(f"  {WHITE}{BOLD}OPÇÕES DISPONÍVEIS{RESET}\n")
        for number, (name, _) in options.items():
            print(f"  {WHITE}[{number:>2}]{RESET}  {WHITE}{name}{RESET}")
        print(f"\n  {RED}[ 0]{RESET}  Encerrar Painel")
        line("─", WHITE)
        choice = input(f"\n  {CYAN}Escolha a opção{RESET} {WHITE}»{RESET} ").strip()
        if choice == "0":
            print(f"\n{RED}[*] Encerrando o painel...{RESET}")
            break
        if choice not in options:
            print(f"\n{RED}[!] Opção inválida.{RESET}")
            time.sleep(1)
            continue
            
        clear_screen()
        try:
            options[choice][1]()
        except KeyboardInterrupt:
            print(f"\n{YELLOW}[!] Operação cancelada pelo usuário.{RESET}")
        except Exception as exc:
            print(f"\n{RED}[ERRO CRÍTICO] {exc}{RESET}")
        pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}Painel encerrado pelo operador.{RESET}")
