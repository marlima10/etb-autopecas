# Instalação do catálogo ETB

Este guia instala o catálogo em um computador com **Windows 10/11** ou **Ubuntu**. A instalação precisa de internet uma única vez, para baixar o Python e as bibliotecas. Depois disso o catálogo funciona sem internet.

O catálogo roda só no próprio computador, no endereço `http://127.0.0.1:5000`. Outros computadores da rede não conseguem acessá-lo.

## O que é necessário

| Item | Versão | Para quê |
| --- | --- | --- |
| Python | 3.12 ou superior | Executa o catálogo. O SQLite (3.31 ou superior) já vem junto com o Python. |
| Navegador | Chrome, Edge ou Firefox atual | Abre as telas do catálogo |
| Espaço em disco | Cerca de 200 MB, mais as fotos das peças | Ambiente Python, banco e imagens |

As bibliotecas do catálogo (Flask, Waitress e Pillow) estão listadas em `requirements.txt` e são instaladas pelos comandos abaixo.

Só quem for **desenvolver** o projeto precisa também das ferramentas de desenvolvimento (pytest, Ruff, Playwright), do Chromium de teste e da CLI do OpenSpec. Veja [Instalação para desenvolvimento](#instalação-para-desenvolvimento).

---

## Windows 10 e 11

### 1. Instalar o Python

**Opção A: instalador do site oficial**

1. Acesse <https://www.python.org/downloads/windows/> e baixe o instalador do **Python 3.12** ou mais recente (Windows installer, 64-bit).
2. Abra o instalador e, na primeira tela, **marque "Add python.exe to PATH"**.
3. Clique em **Install Now** e aguarde.

**Opção B: pelo terminal, com o winget**

Abra o **Prompt de Comando** ou o **PowerShell** e execute:

```bat
winget install -e --id Python.Python.3.12
```

**Conferir a instalação.** Feche e abra de novo o Prompt de Comando e execute:

```bat
py -3 --version
```

A resposta deve ser `Python 3.12.x` ou superior.

### 2. Copiar o projeto

Copie a pasta `catalogo_etb` para um local fixo, por exemplo `C:\ETB\catalogo_etb`. Evite pastas sincronizadas pelo OneDrive, porque o banco de dados é gravado o tempo todo.

### 3. Criar o ambiente e instalar as bibliotecas

No Prompt de Comando, entre na pasta do projeto e execute:

```bat
cd C:\ETB\catalogo_etb
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Abrir o catálogo

Dê dois cliques em **`iniciar.bat`**, ou execute `iniciar.bat` no Prompt de Comando. O navegador abre o catálogo em `http://127.0.0.1:5000`.

- A janela preta do terminal precisa ficar aberta enquanto você usa o catálogo. Para encerrar, pressione **Ctrl+C** nela ou feche a janela.
- Para criar um atalho na área de trabalho, clique com o botão direito em `iniciar.bat` → **Enviar para** → **Área de trabalho (criar atalho)**.
- Na primeira execução, o Windows pode exibir um aviso do Firewall. O catálogo escuta só no próprio computador, então você pode **cancelar** o pedido de acesso à rede.

---

## Ubuntu

### 1. Instalar o Python

**Ubuntu 24.04 ou mais recente.** O Python 3.12 já vem instalado. Falta só o módulo de ambientes virtuais:

```sh
sudo apt update
sudo apt install python3 python3-venv
python3 --version
```

**Ubuntu 22.04.** O Python do sistema é o 3.10, antigo demais. Instale o 3.12 pelo repositório deadsnakes:

```sh
sudo apt update
sudo apt install software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.12 python3.12-venv
python3.12 --version
```

No Ubuntu 22.04, use `python3.12` no lugar de `python3` no passo 3.

### 2. Copiar o projeto

Copie a pasta `catalogo_etb` para a sua pasta pessoal, por exemplo `~/catalogo_etb`.

### 3. Criar o ambiente e instalar as bibliotecas

```sh
cd ~/catalogo_etb
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

### 4. Abrir o catálogo

```sh
cd ~/catalogo_etb
./iniciar.sh
```

O navegador abre o catálogo em `http://127.0.0.1:5000`. Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** para encerrar.

Se aparecer `Permissão negada`, libere a execução do script uma vez com `chmod +x iniciar.sh`.

---

## Onde ficam os dados

Todos os dados ficam na pasta `instance/` dentro do projeto:

| Caminho | Conteúdo |
| --- | --- |
| `instance/catalogo-etb.db` | Banco de dados: peças, fornecedores, referências e características |
| `instance/produtos/` | Fotos e desenhos das peças |

- **Cópia de segurança:** com o catálogo **fechado**, copie a pasta `instance/` inteira para outro disco ou pendrive. Banco e imagens precisam ser copiados juntos.
- **Outro local para o banco:** defina a variável `ETB_BANCO` com o caminho do arquivo `.db`. A pasta `produtos/` passa a ficar ao lado desse arquivo.

## Atualizar para uma nova versão

1. Feche o catálogo e faça uma cópia de segurança da pasta `instance/`.
2. Substitua os arquivos do projeto pelos da nova versão, **sem apagar a pasta `instance/`**.
3. Reinstale as bibliotecas, porque a lista pode ter mudado:
   - Windows: `.venv\Scripts\python.exe -m pip install -r requirements.txt`
   - Ubuntu: `.venv/bin/python -m pip install -r requirements.txt`
4. Abra o catálogo. Na primeira abertura, ele atualiza o banco uma única vez e mantém os dados existentes.

## Mudar de computador

Instale o catálogo no computador novo seguindo este guia. Antes de abri-lo pela primeira vez, copie a pasta `instance/` do computador antigo para dentro do projeto novo.

O ambiente `.venv` **não** pode ser copiado entre computadores nem entre Windows e Ubuntu. Crie-o de novo no destino (passo 3).

## Problemas comuns

| Sintoma | Causa e solução |
| --- | --- |
| Windows: `'py' não é reconhecido` | O Python não foi instalado ou o terminal foi aberto antes da instalação. Feche e abra o terminal. Se persistir, reinstale marcando "Add python.exe to PATH". |
| Ubuntu: `ensurepip is not available` ao criar o `.venv` | Falta o pacote de ambientes virtuais. Instale `python3-venv` (ou `python3.12-venv` no 22.04), apague a pasta `.venv` e repita o passo 3. |
| `No module named flask` ou `waitress` | As bibliotecas não foram instaladas no `.venv`. Repita o passo 3. |
| Windows: o `iniciar.bat` fecha e mostra um erro sobre `.venv\Scripts\python.exe` | O ambiente não foi criado nessa pasta. Repita o passo 3 dentro da pasta do projeto. |
| `Address already in use` / porta 5000 ocupada | O catálogo já está aberto em outra janela, ou outro programa usa a porta 5000. Feche a outra janela do catálogo. |
| O navegador não abriu sozinho | Abra o navegador e acesse `http://127.0.0.1:5000`. |
| Erro na instalação do Pillow no Ubuntu 22.04 | Confira que o ambiente usa o Python 3.12 (`.venv/bin/python --version`) e atualize o pip antes de instalar. |

---

## Instalação para desenvolvimento

Necessária apenas para alterar o código e rodar os testes.

### Ferramentas Python e navegador de teste

Windows:

```bat
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m playwright install chromium
```

Ubuntu (o `--with-deps` instala as bibliotecas do sistema que o Chromium usa e pede a senha do `sudo`):

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m playwright install --with-deps chromium
```

Em vez do Chromium de teste, você pode indicar um Chrome já instalado na variável `ETB_CHROMIUM`.

### CLI do OpenSpec

Instale o **Node.js** em versão LTS recente: no Windows, pelo instalador de <https://nodejs.org/> ou com `winget install OpenJS.NodeJS.LTS`; no Ubuntu, pelo nvm ou pelo instalador do site. Depois instale a CLI na versão indicada na seção OpenSpec do [README](README.md#openspec):

```sh
npm install -g @fission-ai/openspec@2.4.1
openspec --version
```

### Conferir a instalação

Com o ambiente ativado (`.venv\Scripts\activate.bat` no Windows ou `source .venv/bin/activate` no Ubuntu), execute:

```sh
python -m unittest discover -s tests -v
python -m pytest -q
python -m ruff check .
openspec validate --all --strict --no-interactive
python -m tests.e2e.layout
python -m tests.e2e.navegador
```

Todos devem terminar sem falhas. As regras de trabalho estão em [AGENTS.md](AGENTS.md) e o padrão visual em [docs/padrao-de-layout.md](docs/padrao-de-layout.md).
