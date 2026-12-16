import argparse
import webbrowser

from waitress import create_server

from backend.app import create_app

if __name__ == "__main__":
    opcoes = argparse.ArgumentParser(description="Iniciar o catálogo local da ETB.")
    opcoes.add_argument("--abrir", action="store_true", help="Abrir o catálogo no navegador.")
    argumentos = opcoes.parse_args()
    servidor = create_server(create_app(), host="127.0.0.1", port=5000)
    endereco = "http://127.0.0.1:5000"
    print(f"Catálogo ETB disponível em {endereco}", flush=True)
    if argumentos.abrir:
        webbrowser.open(endereco)
    servidor.run()
