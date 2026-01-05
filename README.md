# Calculadora de Sub-rede IPv4

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-blueviolet?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

Ferramenta desktop pra calcular sub-redes IPv4 de forma rápida e prática. Interface dark mode, copia valores com um clique, e não precisa instalar nada além do Python.

Útil pra quem trabalha com redes, estuda pra certificações (CCNA, etc) ou só precisa calcular uma sub-rede sem abrir o terminal.

## O que ela faz

- Calcula endereço de rede, broadcast, máscara e wildcard
- Mostra o range de hosts utilizáveis (primeiro e último)
- Conta quantos hosts cabem na sub-rede
- Identifica a classe do IP (A, B, C...) e se é público ou privado
- Mostra tudo em binário também, pra quem tá estudando
- Botão de copiar em cada campo (economiza tempo)
- Scroll do mouse no campo CIDR (qualidade de vida)

## Como rodar

Precisa ter **Python 3.8+** instalado.

```bash
# Clona o repo
git clone https://github.com/RyanNishikawa/calculadora-subrede.git
cd calculadora-subrede

# Cria venv (recomendado)
python -m venv venv

# Ativa (Windows)
.\venv\Scripts\activate

# Ativa (Linux/Mac)
source venv/bin/activate

# Instala dependências
pip install -r requirements.txt

# Roda
python main.py
```

## Stack

- **Python** - linguagem principal
- **CustomTkinter** - framework de UI moderna em cima do Tkinter
- **ipaddress** - lib nativa do Python pra manipular IPs (não precisa instalar nada extra)

## Screenshot

*(em breve)*

---

Feito por **Ryan Nishikawa**
