# summer-job-finder

Skill para **Claude Code** e **Codex** que ajuda a conseguir um summer job (ou winter job, estágio de pesquisa, período
como visitante) em qualquer universidade do mundo, escrevendo direto para os professores.

É o passo a passo da live ["Como conquistar oportunidades internacionais"](https://www.youtube.com/watch?v=TGO4Epf6rsw),
transformado em skill.

## O que ela faz

1. **Entende você**: lê seu CV ou uma breve explicação do que você faz e do que tem interesse.
2. **Escolhe as universidades**: sua lista, os países que você quer, ou as 50 melhores da sua área em um ranking puxado
   on-line na hora.
3. **Acha os professores**: entra em Faculty / People / Labs, filtra pela sua área e lê o e-mail na página oficial.
4. **Monta a planilha** (`contacts.csv`): nome, e-mail, site, área, laboratório, universidade, status e datas.
5. **Prepara CV e personal letter** em inglês, no formato do país.
6. **Escreve um e-mail por professor**, ligado à pesquisa dele. A skill prepara, você revisa e envia.
7. **Acompanha**: quem respondeu, para quem mandar o follow-up, quando subir para universidades mais difíceis.
8. **Treina a entrevista** e orienta sobre ajuda financeira e visto.

Ela não inventa e-mails nem experiências, e não envia nada sozinha.

## Instalar

```bash
git clone https://github.com/JonathanTsen/summer-job-finder.git
cd summer-job-finder
./install.sh
```

O script cria um link em `~/.claude/skills` (Claude Code) e em `~/.agents/skills` (Codex). Mantenha a pasta clonada:
`git pull` atualiza os dois. No Windows, copie `skills/summer-job-finder` para essas duas pastas.

Precisa de Python 3.9 ou mais novo e internet. Nenhuma chave é obrigatória. Se bater no limite diário gratuito do
OpenAlex, crie uma chave grátis e defina `OPENALEX_API_KEY`.

## Usar

No Claude Code, `/summer-job-finder`. No Codex, `$summer-job-finder`. Ou peça direto:

> Quero um summer job. Meu CV está em ~/Downloads/cv.pdf. Curto visão computacional para agricultura. Pega as 50
> melhores universidades da minha área.

> Faço psicologia, 3º ano, trabalhei na clínica-escola. Quero Canadá ou Portugal.

## Fontes dos dados

- Ranking: [ShanghaiRanking por área](https://www.shanghairanking.com/rankings/gras). QS, THE e outros por busca na web.
- Pesquisadores: [OpenAlex](https://openalex.org), só para sugerir nomes. Cada um é conferido no site da universidade.

## Testes

```bash
python3 -m unittest discover -s tests          # sem internet
LIVE=1 python3 -m unittest discover -s tests   # também testa as fontes on-line
```

## Licença

MIT
