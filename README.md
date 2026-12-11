# Site pessoal — pesquisador em Machine Learning

Site acadêmico minimalista em **Python + Flask**: uma coluna, uma fonte, preto e branco.
Todo o conteúdo fica em arquivos simples, então você não precisa mexer em código para atualizá-lo.

## Instalação (uma vez)

```powershell
cd site
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Rodar localmente

```powershell
python run.py               # http://127.0.0.1:5000
python run.py --port 8000   # outra porta
```

Para mudanças de **conteúdo** (textos e arquivos), basta salvar e apertar **F5** no navegador.

## Publicar online (GitHub Pages)

O GitHub Pages só hospeda arquivos estáticos (não roda Python). Por isso o site é publicado
como uma cópia em HTML gerada pelo `build.py`. O GitHub faz isso sozinho a cada `git push`,
pelo workflow em `.github/workflows/deploy.yml`.

**Configuração (uma vez só)**

1. No GitHub, crie um repositório **público** chamado `SEU-USUARIO.github.io`, vazio
   (sem README, sem .gitignore, sem licença).
2. Envie esta pasta para ele:
   ```powershell
   git remote add origin https://github.com/SEU-USUARIO/SEU-USUARIO.github.io.git
   git push -u origin main
   ```
3. No repositório, abra **Settings → Pages** e, em *Build and deployment → Source*,
   escolha **GitHub Actions**.
4. Abra a aba **Actions**. Se o workflow "Deploy to GitHub Pages" falhou porque o passo 3
   ainda não tinha sido feito, clique nele e em **Re-run all jobs**.

Em cerca de um minuto o site estará em `https://SEU-USUARIO.github.io`.

**No dia a dia**: edite os arquivos e envie.

```powershell
git add -A
git commit -m "Paper a Day: attention is all you need"
git push
```

O site online se atualiza em cerca de um minuto. Se algum arquivo tiver erro, o build
falha (aparece em vermelho na aba Actions) e o site continua com a versão anterior.

**Ver a versão estática antes de publicar** (opcional):

```powershell
python build.py
python -m http.server 8000 --directory build    # http://localhost:8000
```

> O repositório é público: tudo nesta pasta fica visível no GitHub, inclusive posts com
> `draft: true` (eles não aparecem no *site*, mas o arquivo pode ser lido no repositório).

## Onde fica cada coisa

```
site/
├── run.py                  ← inicia o servidor local
├── build.py                ← gera a cópia estática para o GitHub Pages
├── requirements.txt
├── .github/workflows/      ← publicação automática no GitHub Pages
├── content/                ← TUDO que você edita fica aqui
│   ├── data/               ← textos (YAML, com instruções em comentários)
│   │   ├── profile.yaml        nome, cargo, bio, interesses, e-mail, links
│   │   └── publications.yaml   publicações
│   ├── paper-a-day/        ← um arquivo .md por artigo lido (página Paper a Day)
│   ├── essays/             ← um arquivo .md por ensaio (página Essays)
│   └── files/              ← arquivos: basta substituir
│       ├── photo.jpg           sua foto
│       ├── cv.pdf              seu currículo
│       └── papers/             PDFs dos artigos (e pôsteres, slides… se quiser linkar)
└── website/                ← código do site
    ├── config.py               pastas, nomes de arquivos, porta
    ├── content/                leitura dos YAML, dos posts e dos arquivos
    ├── routes/                 páginas, posts, arquivos, favicon/sitemap, erros
    ├── templates/              HTML (Jinja2)
    └── static/                 style.css, site.js, o jogo (js/games/), avatar padrão
```

## Atualizando o conteúdo

Todos os arquivos atuais são **placeholders**: substitua pelos seus.

| Para trocar…    | Faça isto |
|-----------------|-----------|
| **Foto**        | Substitua `content/files/photo.jpg` (aceita `.jpg`, `.png`, `.webp`, `.avif`, `.svg`, com o nome `photo` ou `foto`). Ela aparece recortada em círculo, então uma foto quadrada e centrada no rosto fica melhor. |
| **CV**          | Substitua `content/files/cv.pdf`. A página /cv mostra o PDF embutido, a data de atualização e o link de download. |
| **Publicações** | Edite `publications.yaml`. Cada artigo tem um único `link`: uma URL (arXiv, revista…) ou um PDF em `content/files/papers/`. O BibTeX é gerado automaticamente se você não informar um. |
| **Textos**      | `profile.yaml` (nome, cargo, bio, interesses, e-mail). A bio aceita Markdown: `**negrito**`, `*itálico*`, `[link](https://…)`. |
| **Links**       | Em `profile.yaml`, seção `links`: cada item vira uma caixa com ícone na página inicial (Google Scholar, GitHub, LinkedIn, ORCID…). Apague a linha para remover a caixa. |

Se algum YAML tiver erro de formatação, o site mostra uma mensagem explicando qual arquivo
corrigir, em vez de quebrar.

## Publicando no Paper a Day e em Essays

Cada post é um arquivo Markdown (`.md`) na pasta da página:

1. Copie o modelo `_modelo.md` da pasta (`content/paper-a-day/` ou `content/essays/`).
   Arquivos que começam com `_` não aparecem no site.
2. Renomeie para `AAAA-MM-DD-titulo-curto.md`, por exemplo
   `2027-01-02-attention-is-all-you-need.md`. A data do post vem do nome do arquivo e
   o endereço da página vem do resto do nome: `/paper-a-day/attention-is-all-you-need`.
3. Preencha o cabeçalho entre as linhas `---` e escreva o texto em Markdown abaixo dele.
4. Salve e aperte **F5**. Não precisa reiniciar o servidor.

Campos do cabeçalho:

| Campo      | Onde               | O que é |
|------------|--------------------|---------|
| `title`    | ambas              | título (no Paper a Day, o título do artigo) |
| `authors`  | Paper a Day        | autores do artigo, em lista; na listagem aparecem como "Primeiro et al." se forem mais de 3 |
| `venue`    | Paper a Day        | evento/revista e ano, ex.: `NeurIPS 2025` |
| `link`     | Paper a Day        | link para o artigo (botão "Read the paper") |
| `tldr`     | Paper a Day        | uma frase exibida na listagem |
| `summary`  | Essays             | uma frase exibida na listagem |
| `date`     | ambas (opcional)   | se preenchido, substitui a data do nome do arquivo |
| `draft`    | ambas (opcional)   | `true` para escrever sem publicar ainda |

No texto você pode usar títulos (`## Summary`), listas, citações (`>`), `código`, links e
imagens (coloque a imagem em `content/files/` e use `![descrição](/files/nome.png)`).
Os posts atuais são **exemplos**: apague-os quando publicar os seus.

## Páginas

- **Barra superior**: ícones de Home, Publications, Paper a Day, Essays e Games, com sua foto no canto direito
- **Home**: nome, cargo, foto, bio, interesses, e-mail e caixas com ícone para CV, Google Scholar, GitHub e LinkedIn
- **Publications**: lista por ano; cada artigo tem só **Read the paper**, **Abstract** e **BibTeX** (com botão de copiar); seu nome em destaque na lista de autores (`author_names` em `profile.yaml`). No topo há uma fileira de caixinhas: **All** (o padrão, mostra tudo) e uma para cada ano. Cada ano tem sua página (por exemplo `/publications/2025/`), criada sozinha a partir do campo `year`
- **Paper a Day**: um artigo lido por dia, com resumo e análise. A navegação é por calendário: os anos ficam numa coluna à esquerda e os 12 meses ao lado. Cada mês tem sua página (por exemplo `/paper-a-day/2027/01/`), com a lista dos artigos daquele mês. Meses sem artigos aparecem apagados, e `/paper-a-day/` abre no mês mais recente. Cada post tem sua página, com links para o anterior e o próximo. Tudo isso é gerado sozinho a partir da data de cada arquivo
- **Essays**: ensaios e textos de opinião, agrupados por ano
- **Games**: um jogo simples para jogar no navegador, o **Rebound** (raquete e bola: quebre todos os blocos). Usa as cores do site e segue o modo noturno/diurno. O recorde fica salvo só no navegador do visitante. O código do jogo está em `website/static/js/games/rebound.js`; no topo do arquivo dá para ajustar velocidade, vidas e o desenho de cada fase
- **CV** (pela caixa "CV" da Home): o PDF embutido, com links para abrir e baixar (no celular aparecem só os links)

## Personalização visual

Cores, fonte e largura da coluna ficam nas variáveis no início de
`website/static/css/style.css`. Os títulos e as frases de introdução das páginas
Paper a Day e Essays ficam em `website/routes/posts.py`.

O site abre no **modo noturno**. O botão de sol/lua no canto direito da barra
superior troca para o modo diurno, e o navegador do visitante lembra a escolha.
No `style.css`, as cores do modo noturno ficam em `:root` e as do diurno em
`:root[data-theme="light"]`. Para o site abrir no modo diurno, troque
`data-theme="dark"` por `data-theme="light"` na tag `<html>` de
`website/templates/base.html`.
