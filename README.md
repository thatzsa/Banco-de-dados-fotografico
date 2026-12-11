# Banco-de-dados-fotografico

Aplicativo desktop em Python para catalogar fotografias que permanecem em um HD externo.

## O que esta versão já faz

- Selecionar a pasta principal de fotografias.
- Indexar imagens JPG, JPEG, PNG, TIFF, BMP e WEBP sem copiá-las.
- Criar um banco SQLite local ao programa.
- Classificar uma fotografia por vez.
- Registrar data, coloração, tipo, portfólio, desfoque e observações.
- Pesquisar por coloração, tipo, portfólio, nome, caminho e observações.
- Exibir miniaturas dos resultados e abrir a foto original no visualizador padrão.

No terminal, dentro dessa pasta:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python run.py
```

## Gerar executável Windows

Execute `build_windows.bat`. O executável será gerado em `dist/PhotoArchive/PhotoArchive.exe`.

Copie a pasta `dist/PhotoArchive` para o HD externo. Na primeira execução, selecione a pasta `Fotos` do HD.

## Organização sugerida no HD

```text
HD/
  PhotoArchive/
    PhotoArchive.exe
    _internal/
    database.db
    settings.txt
    Fotos/
      2024/
      2025/
  Backups/
```

O banco e as configurações ficam ao lado do executável. As fotos ficam na pasta selecionada.

## Observações importantes

- Esta é uma primeira versão funcional, ainda não uma versão final de produção.
- Faça backup periódico de `database.db`.
- Não desconecte o HD enquanto o programa estiver aberto ou indexando.
- Se a pasta de fotos for movida, selecione novamente a pasta no programa.
- A indexação pode demorar na primeira execução; as fotos não são copiadas nem alteradas.
- A data da fotografia é um campo manual nesta versão. A leitura automática de EXIF será adicionada depois.
- A pesquisa limita a exibição a 500 resultados por vez para manter a interface responsiva.
- As miniaturas são carregadas sob demanda nesta versão; cache persistente será uma melhoria futura.
- O executável deve ser gerado no Windows para ser executado no Windows.
