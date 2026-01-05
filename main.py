"""
Calculadora de Sub-rede IPv4
Ferramenta para cálculos de redes e máscaras
Autor: Ryan Nishikawa
"""

import customtkinter as ctk
import ipaddress
from typing import Dict
import tkinter.messagebox as mb

# Tema escuro pq ninguém merece ficar cego de madrugada
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Cores do app - peguei uma paleta dark mode decente
COLORS = {
    "primary": "#3B8ED0",
    "primary_hover": "#36719E",
    "success": "#2CC985",
    "success_hover": "#25A96F",
    "danger": "#E74C3C",
    "danger_hover": "#C0392B",
    "card_bg": "#2B2B2B",
    "text_light": "#E0E0E0",
    "text_dim": "#888888",
    "accent": "#1F6AA5"
}


class SubnetCalculator:
    """
    Faz toda a mágica dos cálculos de rede.
    Usa a lib ipaddress que já vem no Python - vida é muito curta pra fazer isso na mão.
    """
    
    @staticmethod
    def calcular(ip: str, cidr: int) -> Dict[str, str]:
        try:
            # strict=False pra não reclamar se o IP não for exatamente o endereço de rede
            rede = ipaddress.IPv4Network(f"{ip}/{cidr}", strict=False)
            
            # Wildcard é só inverter os bits da máscara (XOR com tudo 1)
            netmask_int = int(rede.netmask)
            wildcard_int = netmask_int ^ 0xFFFFFFFF
            wildcard = ipaddress.IPv4Address(wildcard_int)
            
            # Pega primeiro e último host válido
            hosts = list(rede.hosts())
            primeiro_host = str(hosts[0]) if hosts else "N/A"
            ultimo_host = str(hosts[-1]) if hosts else "N/A"
            
            # Total de hosts = total de IPs - 2 (rede e broadcast)
            num_hosts = rede.num_addresses - 2 if rede.num_addresses > 2 else 0
            
            return {
                "rede": str(rede.network_address),
                "broadcast": str(rede.broadcast_address),
                "mascara": str(rede.netmask),
                "wildcard": str(wildcard),
                "primeiro_host": primeiro_host,
                "ultimo_host": ultimo_host,
                "total_hosts": f"{num_hosts:,}".replace(",", "."),  # formato BR
                "total_enderecos": f"{rede.num_addresses:,}".replace(",", "."),
                "cidr": f"/{rede.prefixlen}",
                "classe": SubnetCalculator._identificar_classe(rede.network_address),
                "tipo": "Privado" if rede.is_private else "Público",
                "bin_ip": SubnetCalculator._ip_to_binary(ip),
                "bin_mascara": SubnetCalculator._ip_to_binary(str(rede.netmask)),
                "bin_rede": SubnetCalculator._ip_to_binary(str(rede.network_address))
            }
        except Exception as e:
            raise ValueError(f"Dados inválidos: {str(e)}")

    @staticmethod
    def _ip_to_binary(ip: str) -> str:
        """Converte IP pra binário formatado com pontos entre octetos."""
        try:
            return '.'.join([format(int(x), '08b') for x in ip.split('.')])
        except:
            return "N/A"

    @staticmethod
    def _identificar_classe(ip_obj) -> str:
        """Identifica classe do IP (A, B, C, D ou E) pelo primeiro octeto."""
        primeiro_octeto = int(str(ip_obj).split('.')[0])
        if 1 <= primeiro_octeto <= 126: return "A"
        elif 128 <= primeiro_octeto <= 191: return "B"
        elif 192 <= primeiro_octeto <= 223: return "C"
        elif 224 <= primeiro_octeto <= 239: return "D (Multicast)"
        else: return "E (Experimental)"


class ResultCard(ctk.CTkFrame):
    """
    Card reutilizável pra mostrar um grupo de resultados.
    Cada campo tem um botãozinho de copiar do lado.
    """
    
    def __init__(self, master, titulo: str, dados: list, app_ref, **kwargs):
        super().__init__(master, fg_color=COLORS["card_bg"], corner_radius=12, **kwargs)
        self.app_ref = app_ref  # ref pro app principal (pra usar clipboard)
        self.labels = {}
        
        # Título do card
        ctk.CTkLabel(
            self, 
            text=titulo, 
            font=ctk.CTkFont(size=15, weight="bold"), 
            text_color=COLORS["primary"]
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=(12, 8))
        
        self.grid_columnconfigure(1, weight=1)
        
        # Monta cada linha de dado
        for idx, (label_text, key) in enumerate(dados):
            row = idx + 1
            
            # Label com nome do campo
            ctk.CTkLabel(
                self, 
                text=label_text, 
                font=ctk.CTkFont(size=12), 
                text_color=COLORS["text_dim"]
            ).grid(row=row, column=0, sticky="w", padx=15, pady=4)
            
            # Container pro valor + botão copiar
            val_frame = ctk.CTkFrame(self, fg_color="transparent")
            val_frame.grid(row=row, column=1, sticky="ew", padx=15, pady=4)
            val_frame.grid_columnconfigure(0, weight=1)
            
            # Valor em si
            lbl_val = ctk.CTkLabel(
                val_frame, 
                text="---", 
                font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
                text_color=COLORS["text_light"],
                anchor="e"
            )
            lbl_val.grid(row=0, column=0, sticky="ew", padx=(0, 8))
            self.labels[key] = lbl_val
            
            # Botão copiar
            btn_copy = ctk.CTkButton(
                val_frame,
                text="📋",
                width=28,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color="transparent",
                border_width=1,
                border_color=COLORS["text_dim"],
                text_color=COLORS["text_dim"],
                hover_color=COLORS["primary_hover"],
                command=lambda k=key: self.copiar_valor(k)
            )
            btn_copy.grid(row=0, column=1)

    def atualizar(self, dados_calculados: Dict[str, str]):
        """Preenche os valores nos labels."""
        for key, widget in self.labels.items():
            if key in dados_calculados:
                widget.configure(text=dados_calculados[key])

    def limpar(self):
        """Reseta tudo pra ---"""
        for widget in self.labels.values():
            widget.configure(text="---")

    def copiar_valor(self, key):
        """Copia o valor pro clipboard e avisa o usuário."""
        texto = self.labels[key].cget("text")
        if texto and texto != "---":
            self.app_ref.clipboard_clear()
            self.app_ref.clipboard_append(texto)
            self.app_ref.notificar_copia(texto)


class App(ctk.CTk):
    """Janela principal da aplicação."""
    
    def __init__(self):
        super().__init__()
        
        self.title("Calculadora de Sub-rede")
        self.geometry("900x750")
        self.minsize(750, 650)
        
        # Layout principal - uma coluna que expande
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # área de resultados expande
        
        self.calc = SubnetCalculator()
        
        # Monta a interface
        self._criar_header()
        self._criar_inputs()
        self._criar_resultados()
        self._criar_status_bar()
        
        # Enter pra calcular - qualidade de vida básica
        self.bind('<Return>', lambda e: self.executar_calculo())

    def _criar_header(self):
        """Barra azul no topo com o título."""
        frm_header = ctk.CTkFrame(self, fg_color=COLORS["accent"], corner_radius=0, height=70)
        frm_header.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkLabel(
            frm_header, 
            text="🌐  Calculadora de Sub-rede", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(side="left", padx=25, pady=18)

    def _criar_inputs(self):
        """Área de entrada: IP, CIDR e botões."""
        frm_input = ctk.CTkFrame(self, fg_color="transparent")
        frm_input.grid(row=1, column=0, sticky="ew", padx=25, pady=15)
        frm_input.grid_columnconfigure(1, weight=1)  # campo IP expande
        
        # Campo IP
        ctk.CTkLabel(
            frm_input, 
            text="Endereço IP", 
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.entry_ip = ctk.CTkEntry(
            frm_input,
            placeholder_text="Ex: 192.168.1.0",
            height=42,
            font=ctk.CTkFont(size=14)
        )
        self.entry_ip.grid(row=0, column=1, padx=10, sticky="ew")
        
        # Campo CIDR - digitável e com scroll
        ctk.CTkLabel(
            frm_input, 
            text="CIDR", 
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=2, padx=10, sticky="w")
        
        self.entry_cidr = ctk.CTkEntry(
            frm_input,
            placeholder_text="/24",
            width=70,
            height=42,
            font=ctk.CTkFont(family="Consolas", size=14),
            justify="center"
        )
        self.entry_cidr.insert(0, "24")
        self.entry_cidr.grid(row=0, column=3, padx=10)
        
        # Scroll do mouse muda o CIDR - muito mais rápido que ficar digitando
        self.entry_cidr.bind("<MouseWheel>", self._on_cidr_scroll)
        
        # Botão calcular
        ctk.CTkButton(
            frm_input,
            text="Calcular",
            command=self.executar_calculo,
            height=42,
            width=110,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=4, padx=10)
        
        # Botão limpar
        ctk.CTkButton(
            frm_input,
            text="Limpar",
            command=self.limpar_tudo,
            height=42,
            width=90,
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=5, padx=(10, 0))

    def _on_cidr_scroll(self, event):
        """Handler pro scroll do mouse no campo CIDR."""
        try:
            current = int(self.entry_cidr.get())
        except:
            current = 24  # valor default se der ruim
        
        # Scroll pra cima aumenta, pra baixo diminui
        if event.delta > 0:
            novo = min(current + 1, 32)
        else:
            novo = max(current - 1, 1)
        
        self.entry_cidr.delete(0, 'end')
        self.entry_cidr.insert(0, str(novo))
        return "break"  # evita que o scroll propague

    def _criar_resultados(self):
        """Área com os cards de resultado - scrollável caso a janela seja pequena."""
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=2, column=0, sticky="nsew", padx=25, pady=10)
        self.scroll_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.cards = []
        
        # Card de endereçamento
        card_rede = ResultCard(self.scroll_frame, "Endereçamento", [
            ("Endereço de Rede", "rede"),
            ("Broadcast", "broadcast"),
            ("Máscara", "mascara"),
            ("Wildcard", "wildcard"),
            ("CIDR", "cidr")
        ], app_ref=self)
        card_rede.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.cards.append(card_rede)
        
        # Card de capacidade/hosts
        card_host = ResultCard(self.scroll_frame, "Capacidade", [
            ("Primeiro Host", "primeiro_host"),
            ("Último Host", "ultimo_host"),
            ("Hosts Válidos", "total_hosts"),
            ("Total de IPs", "total_enderecos"),
            ("Classe", "classe"),
            ("Tipo", "tipo")
        ], app_ref=self)
        card_host.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        self.cards.append(card_host)
        
        # Card binário - largura total pq os valores são grandes
        card_bin = ResultCard(self.scroll_frame, "Representação Binária", [
            ("IP em Binário", "bin_ip"),
            ("Máscara em Binário", "bin_mascara"),
            ("Rede em Binário", "bin_rede")
        ], app_ref=self)
        card_bin.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        self.cards.append(card_bin)

    def _criar_status_bar(self):
        """Barra de status no rodapé - mostra feedback das ações."""
        self.status_bar = ctk.CTkLabel(
            self, 
            text="Pronto", 
            text_color=COLORS["text_dim"], 
            anchor="w",
            font=ctk.CTkFont(size=12)
        )
        self.status_bar.grid(row=3, column=0, sticky="ew", padx=25, pady=8)

    def executar_calculo(self):
        """Pega os inputs, valida e calcula."""
        ip = self.entry_ip.get().strip()
        cidr_text = self.entry_cidr.get().strip()
        
        # Valida IP
        if not ip:
            self.status_bar.configure(text="Erro: Informe um endereço IP", text_color=COLORS["danger"])
            return
        
        # Valida CIDR
        try:
            cidr = int(cidr_text)
            if cidr < 1 or cidr > 32:
                raise ValueError()
        except ValueError:
            self.status_bar.configure(text="Erro: CIDR inválido (use 1-32)", text_color=COLORS["danger"])
            return

        # Tenta calcular
        try:
            resultados = self.calc.calcular(ip, cidr)
            for card in self.cards:
                card.atualizar(resultados)
            self.status_bar.configure(text=f"Calculado: {ip}/{cidr}", text_color=COLORS["success"])
        except ValueError as e:
            self.status_bar.configure(text=f"Erro: {str(e)}", text_color=COLORS["danger"])
            mb.showerror("Erro", str(e))

    def limpar_tudo(self):
        """Reseta campos e resultados."""
        self.entry_ip.delete(0, 'end')
        self.entry_cidr.delete(0, 'end')
        self.entry_cidr.insert(0, "24")
        for card in self.cards:
            card.limpar()
        self.status_bar.configure(text="Campos limpos", text_color=COLORS["text_dim"])

    def notificar_copia(self, texto):
        """Mostra feedback quando algo é copiado."""
        self.status_bar.configure(text=f"Copiado: {texto}", text_color=COLORS["primary"])
        self.after(2500, lambda: self.status_bar.configure(text="Pronto", text_color=COLORS["text_dim"]))


if __name__ == "__main__":
    app = App()
    app.mainloop()