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
6. **Escreve um e-mail por professor**, ligado à pesquisa dele. Você revisa o lote e aprova.
7. **Envia do seu e-mail** os que você aprovou, um por vez, em dia útil e no horário do professor.
8. **Monitora**: marca na planilha cada envio, resposta, resposta automática e endereço que não existe, e avisa para quem
   mandar o follow-up.
9. **Treina a entrevista** e orienta sobre ajuda financeira e visto.

Ela não inventa e-mails nem experiências, e não envia nada sem a sua aprovação.

## Conectar seu e-mail

Você sempre pode escolher: conectar o e-mail (mais rápido) ou enviar pelo navegador, **sem dar nenhuma senha**.

| Conta | Como a skill envia |
|---|---|
| Gmail, Google Workspace, Yahoo, iCloud, AOL, Zoho, Fastmail, GMX, UOL, BOL, Terra | Direto, com uma senha de app ou da caixa postal, ou pelo navegador, se você preferir |
| Hotmail, Outlook, Live, Microsoft 365, Proton | A IA usa o seu navegador, já logado (a Microsoft desligou o acesso por senha) |
| Prefere clicar você mesmo | A skill deixa os rascunhos prontos na sua caixa |

Para conectar direto, diga "conecta meu Gmail". A skill explica onde clicar e abre uma janelinha com o passo a passo.
Essa senha dá acesso à sua caixa de e-mail. Para apagá-la do computador, diga "desconecta meu e-mail".
**Nunca escreva a senha no chat.**

No Gmail, use uma [senha de app](https://myaccount.google.com/apppasswords), que exige verificação em duas etapas. No Mac a
senha fica no Keychain; nos outros sistemas, num arquivo que só o seu usuário lê (`~/.config/summer-job-finder`). A skill
abre só mensagens dos professores da planilha, respostas aos seus e-mails e avisos de entrega que falhou.

## Instalar

**Jeito fácil:** abra o Claude Code (ou o Codex) e escreva:

> Instala essa skill pra mim: https://github.com/JonathanTsen/summer-job-finder

Depois abra uma conversa nova e diga "quero um summer job".

**Pelo terminal:**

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

## Segurança

Seus arquivos e a senha ficam no seu computador, e a skill não tem servidor nem rastreador. A conversa com a IA passa pela
empresa que a oferece (Anthropic ou OpenAI). Veja o que sai, para onde e como apagar tudo em [Segurança e privacidade](./skills/summer-job-finder/references/privacy.md).

## Fontes dos dados

- Ranking: [ShanghaiRanking por área](https://www.shanghairanking.com/rankings/gras). QS, THE e outros por busca na web.
- Pesquisadores: [OpenAlex](https://openalex.org), só para sugerir nomes. Cada um é conferido no site da universidade.

## Testes

Os testes de envio usam um servidor de e-mail local; o comando está em `tests/test_mailer.py`.

```bash
python3 -m unittest discover -s tests          # sem internet
LIVE=1 python3 -m unittest discover -s tests   # também testa as fontes on-line
```

## Licença

MIT
