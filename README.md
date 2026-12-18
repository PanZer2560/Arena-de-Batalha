# Versao para navegador

Instale as dependencias no Python usado para compilar:

```powershell
py -m pip install pygbag pygame-ce
```

Execute `build_web.bat` nesta pasta. O site gerado fica em `build\web`; publique
o conteudo dessa pasta em um servidor estatico. Para testar localmente, rode:

```powershell
py -m http.server 8000 --directory build\web
```

Abra `http://127.0.0.1:8000` no navegador. Use `127.0.0.1` em vez de
`localhost` para evitar que o Pygbag tente buscar dependencias no servidor
estatico local. O script ativa UTF-8 para evitar falhas de leitura do `main.py`
no Windows e corrige o endereco do BrowserFS no HTML gerado pelo Pygbag.
