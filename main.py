#!/usr/bin/env python3

import os
import feedparser
import time
import random
import subprocess
import pyfiglet

from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from datetime import datetime, timedelta, timezone

# --- CONFIGURAÇÕES ---
LISTA_FEEDS = [
    "https://www.youtube.com/feeds/videos.xml?channel_id=UC4a9x33DHn814zMmTrjh98w",  # Novo Canal do 4 Coisas
]

LIMITE_POSTS_POR_FEED = 10
MINUTOS_MINIMO = 10
MINUTOS_VARIAVEL = 5
BROWSER_CLASS = "app.zen_browser.zen"


def current_datetime():
    weekdays = ["Domingo", "Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado"]
    months = [
        "Janeiro",
        "Fevereiro",
        "Março",
        "Abril",
        "Maio",
        "Junho",
        "Julho",
        "Agosto",
        "Setembro",
        "Outubro",
        "Novembro",
        "Dezembro",
    ]
    now = datetime.now()

    year = now.astimezone(timezone(timedelta(hours=-3))).strftime("%Y")
    month = int(now.astimezone(timezone(timedelta(hours=-3))).strftime("%-m")) - 1
    weekday = int(now.astimezone(timezone(timedelta(hours=-3))).strftime("%w"))
    day = now.astimezone(timezone(timedelta(hours=-3))).strftime("%d")
    time = now.astimezone(timezone(timedelta(hours=-3))).strftime("%H:%M:%S")

    return f"{weekdays[weekday]}, {day} de {months[month]} de {year} às {time}"


def print_header(p_msg: str):
    console = Console()
    title = pyfiglet.figlet_format(
        p_msg,
        font="big",
    )
    console.print(f"[yellow bold]{title}[yellow bold/]")
    console.print(
        Panel.fit(f"[bold white]{current_datetime()}[bold white/]", style="blue")
    )
    console.print("\n")


def abrir_navegador(url):
    # Definimos o ambiente para o subprocesso (opcional, ajuda a manter o isolamento)
    env_atual = os.environ.copy()

    try:
        # Usamos xdg-open que é o padrão do Linux para abrir URLs no navegador padrão
        # Redirecionamos stdout e stderr para o "limbo" (DEVNULL)
        subprocess.Popen(
            ["xdg-open", url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=env_atual,
        )
    except Exception as e:
        print(f"Erro ao abrir o navegador: {e}")


def fechar_aba_ativa():
    """Envia CTRL+W para fechar apenas a aba atual"""

    console = Console()
    try:
        console.print("[bold blue]Enviando CTRL+W para fechar a aba...[bold blue/]")
        # 1. Garante o foco no navegador primeiro
        subprocess.run(
            [
                "hyprctl",
                "dispatch",
                "focuswindow",
                f"class:{BROWSER_CLASS}",
            ],
            stderr=subprocess.DEVNULL,
        )
        time.sleep(0.5)

        # 2. Pressiona CTRL (29), pressiona W (17), solta W, solta CTRL
        subprocess.run(
            ["ydotool", "key", "29:1", "17:1", "17:0", "29:0"],
            check=True,
            stderr=subprocess.DEVNULL,
        )

    except Exception as e:
        console.print(f"[bold red]Erro ao fechar aba: {e}[bold red/]")


def focar_e_executar(key_codes):
    """
    Garante que o navegador esteja em foco e envia as teclas.
    """

    console = Console()
    time.sleep(12)  # Tempo generoso para carregar o player e anúncios iniciais
    try:
        # 1. Tenta focar na janela do navegador (ajuste a classe conforme o seu browser)
        # Classes comuns: 'firefox', 'google-chrome', 'chromium'
        console.print("[bold yellow]Solicitando foco para o navegador...[bold yellow/]")
        subprocess.run(
            [
                "hyprctl",
                "dispatch",
                "focuswindow",
                f"class:{BROWSER_CLASS}",
            ],
            check=False,
        )
        time.sleep(1)  # Pequena pausa para o compositor processar o foco

        # 2. Envia as teclas via ydotool
        for code in key_codes:
            subprocess.run(["ydotool", "key", f"{code}:1", f"{code}:0"], check=True)
            time.sleep(0.5)  # Pausa entre teclas para o player processar

    except Exception as e:
        console.print(f"[bold red]Erro na automação de foco/teclas: {e}[bold red/]")


def processar_painel():
    console = Console()

    cont: int = 1
    while True:
        random.shuffle(LISTA_FEEDS)

        for url in LISTA_FEEDS:
            console.print(Rule(f"FEED: {cont}", style="bold red\n"))
            console.print(
                f"\n[bold yellow]Verificando feed:[bold yellow/] [bold blue]{url}[bold blue/]"
            )
            feed = feedparser.parse(url)

            if not feed.entries:
                continue

            posts = feed.entries[:LIMITE_POSTS_POR_FEED]

            for post in posts:
                console.print(
                    f"[bold yellow]Abrindo vídeo:[bold yellow/] [bold blue]{post.title}[bold blue/]"
                )

                # Abre no navegador padrão
                abrir_navegador(str(post.link))

                # Executa a automação de tela
                focar_e_executar([37, 33])

                # Tempo de exibição do vídeo (intervalo configurado)
                espera = (MINUTOS_MINIMO * 60) + random.randint(
                    0, MINUTOS_VARIAVEL * 60
                )
                console.print(
                    f"[bold yellow]Vídeo em exibição. Próximo em {espera // 60} minutos...[bold yellow/]"
                )
                time.sleep(espera)

                # FECHAR ABA (Essencial para o Hyprland não acumular janelas)
                console.print("[bold blue]Fechando janela atual...[bold blue/]")
                fechar_aba_ativa()
                time.sleep(2)
            cont += 1


if __name__ == "__main__":
    console = Console()
    print_header("Painel de Videos")
    try:
        processar_painel()
    except KeyboardInterrupt:
        console.print("\n[bold red]Script encerrado pelo usuário.[bold red/]")
