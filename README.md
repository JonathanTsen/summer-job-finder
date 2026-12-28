<div align="center">

<a href="https://www.youtube.com/watch?v=TGO4Epf6rsw">
  <img src="./docs/capa.jpg" alt="Globo com uma seta de Marília, no Brasil, até a Universidade de Chicago. Texto: De Marília a Chicago. 757 e-mails. 1 sim." width="100%">
</a>

# summer-job-finder

**Sua IA encontra os professores, escreve os e-mails e acompanha as respostas.<br>Você só precisa de um sim.**

Skill gratuita para **Claude Code** e **Codex** que ajuda a conseguir um summer job, winter job<br>ou estágio de pesquisa em qualquer universidade do mundo.

[![Testes](https://github.com/JonathanTsen/summer-job-finder/actions/workflows/tests.yml/badge.svg)](https://github.com/JonathanTsen/summer-job-finder/actions/workflows/tests.yml)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skill-D97757)](#-comece-agora)
[![Codex](https://img.shields.io/badge/Codex-skill-111111)](#-comece-agora)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-FFC91F)](./LICENSE)

[**Começar**](#-comece-agora) · [**Como funciona**](#-como-funciona) · [**Segurança**](#-segurança) · [**Dúvidas**](#-dúvidas) · [**For AI agents**](#-for-ai-agents)

</div>

---

## 💡 A ideia

A maioria das vagas de pesquisa **nunca é anunciada**. Quem consegue escreve direto para os professores, muitas vezes, com
um e-mail pensado para cada um.

Funciona, mas dá muito trabalho: achar universidades, abrir centenas de páginas, copiar e-mails, escrever, enviar e lembrar
quem respondeu. **Essa parte agora é da IA.**

O método vem da minha live [Como conquistar oportunidades internacionais](https://www.youtube.com/watch?v=TGO4Epf6rsw).

## 🚀 Comece agora

**1.** Abra o Claude Code ou o Codex e cole:

```text
Instala essa skill pra mim: https://github.com/JonathanTsen/summer-job-finder
```

**2.** Abra uma conversa nova e diga o que você quer:

```text
Quero um summer job. Meu CV está em Downloads/cv.pdf.
Curto visão computacional para agricultura.
Pega as 50 melhores universidades da minha área.
```

Não tem CV? Conte em poucas palavras:

```text
Faço psicologia, 3º ano, trabalhei na clínica-escola. Quero Canadá ou Portugal.
```

**Não precisa saber programar.** A IA pergunta o que falta e roda tudo por você.

## 🧭 Como funciona

<img src="./docs/como-funciona.svg" alt="1: Você conta, CV ou poucas palavras. 2: Universidades, as 50 melhores da área. 3: Professores, e-mail na página oficial. 4: Textos, CV, carta e e-mails. 5: Você aprova, nada sai sem o seu sim. 6: Envio, do seu próprio e-mail. 7: Respostas, planilha sempre em dia. 8: Entrevista, treino, bolsa e visto" width="100%">

| | A IA faz | Com qual cuidado |
|:-:|---|---|
| 🎓 | **Escolhe as universidades**: sua lista, seus países ou as 50 melhores da área | Ranking consultado on-line na hora |
| 🔎 | **Acha os professores** que pesquisam o que você gosta | E-mail lido na página oficial, nunca adivinhado |
| ✍️ | **Escreve CV, carta e um e-mail por professor** | Não inventa nada sobre você |
| 📬 | **Envia do seu próprio e-mail**, de manhã no horário do professor, e pula feriados e recesso | Só depois do seu sim, até 30 por dia |
| 📊 | **Mantém a planilha em dia**: enviado, respondeu, voltou | Não escreve duas vezes para a mesma pessoa por engano |
| 🔔 | **Avisa quem merece um lembrete** e treina a entrevista | Um único lembrete por professor |

> [!TIP]
> **Quando escrever?** Para o verão do Hemisfério Norte (maio a agosto), entre **dezembro e fevereiro**. Para o verão do
> Hemisfério Sul, entre **junho e agosto**.

## 📧 Seu e-mail, do seu jeito

Você sempre escolhe entre dois caminhos:

| | Conectar o e-mail | Usar o navegador |
|---|---|---|
| **Como é** | A IA envia direto | A IA escreve e envia no site do seu e-mail, já aberto |
| **Senha** | Senha de app, digitada numa janela própria | **Nenhuma senha para a skill** |
| **Funciona com** | Gmail, Google Workspace, Yahoo, iCloud, AOL, Zoho, Fastmail, GMX, UOL, BOL, Terra | Gmail, Hotmail, Outlook, Microsoft 365, Proton e outros |
| **Melhor para** | Muitos e-mails | Quem prefere não conectar nada |

O caminho do navegador precisa de uma ferramenta que controle o navegador, como o Claude in Chrome. Prefere clicar em
enviar você mesmo? Peça para a IA deixar os e-mails como rascunho.

## 🔒 Segurança

- **Seus arquivos ficam no seu computador.** A skill não tem servidor nem rastreador.
- **Nada é enviado sem a sua aprovação.** No envio direto, você ainda confirma numa janela.
- **A senha fica no seu computador**: no Keychain do Mac, criptografada no Windows, ou num arquivo só seu no Linux.
- **O código é aberto.** Qualquer pessoa pode conferir.

> [!IMPORTANT]
> A conversa, com seu CV e as respostas que a IA lê, passa pela empresa da IA (Anthropic ou OpenAI), e os e-mails passam pelo
> seu provedor. **Nunca escreva sua senha no chat.** Veja [o que sai, para onde e como apagar tudo](./skills/summer-job-finder/references/privacy.md).

## ❓ Dúvidas

<details>
<summary><b>É de graça?</b></summary><br>

A skill é gratuita. Você precisa ter acesso ao Claude Code ou ao Codex, que têm seus próprios planos.
</details>

<details>
<summary><b>Garante uma vaga?</b></summary><br>

Não. Ela aumenta quantos bons e-mails você consegue mandar. Silêncio e "não" fazem parte: na capa são 757 e-mails para 1 sim.
</details>

<details>
<summary><b>Serve para a minha área?</b></summary><br>

Sim, de engenharia a psicologia. O ranking automático cobre 57 áreas; para as outras, a IA procura um ranking na internet.
</details>

<details>
<summary><b>Como crio a senha de app do Gmail?</b></summary><br>

Diga "conecta meu Gmail". Uma janela mostra o passo a passo e abre a [página do Google](https://myaccount.google.com/apppasswords).
É preciso ter a verificação em duas etapas ligada. Essa senha dá acesso à sua caixa de e-mail; você pode cancelá-la quando
quiser na mesma página. Para apagá-la do computador, diga "desconecta meu e-mail".
</details>

<details>
<summary><b>Como instalo pelo terminal?</b></summary><br>

No Mac ou Linux:

```bash
git clone https://github.com/JonathanTsen/summer-job-finder.git
cd summer-job-finder
./install.sh
```

Mantenha a pasta: `git pull` atualiza a skill. No Windows, copie `skills/summer-job-finder` para `.claude\skills` (Claude Code)
e `.agents\skills` (Codex), dentro da sua pasta de usuário. Precisa de Python 3.9 ou mais novo.
</details>

<details>
<summary><b>Preciso ficar acordado para enviar no horário de lá?</b></summary><br>

Não. Você aprova uma vez, e cada e-mail sai sozinho na manhã do professor. Só deixe o computador ligado e com internet. Se ele
estiver desligado na hora, o e-mail sai mais tarde no mesmo dia ou na próxima manhã de trabalho. Se você reiniciar o
computador, abra a IA e diga "confere a fila de e-mails".
</details>

<details>
<summary><b>De onde vêm os dados?</b></summary><br>

Universidades: [ShanghaiRanking por área](https://www.shanghairanking.com/rankings/gras). Ideias de pesquisadores:
[OpenAlex](https://openalex.org). O e-mail de cada professor é conferido no site da universidade.
</details>

## 🤖 For AI agents

> **Read [`AGENTS.md`](./AGENTS.md) first.** It has install steps for each system, the repository map, and the rules.

| Need | Where |
|---|---|
| Install this skill for a user | [`AGENTS.md`](./AGENTS.md#install-for-a-user) |
| Run the skill | [`SKILL.md`](./skills/summer-job-finder/SKILL.md) |
| Send emails or track replies | [`references/sending.md`](./skills/summer-job-finder/references/sending.md) |
| Answer privacy questions | [`references/privacy.md`](./skills/summer-job-finder/references/privacy.md) |

**In one line:** an agent skill that finds professors at any university, verifies their emails on official pages, drafts
tailored emails, sends only what the user approved from the user's own mailbox, and tracks replies in a local CSV.
Python 3.9+, standard library only, no API key required.

## 👋 Quem fez

<div align="center">

Oi, eu sou o **Jonathan Tsen**. Se a skill te ajudar, deixa uma ⭐ e me conta como foi!

[![YouTube](https://img.shields.io/badge/YouTube-@JonathanTsenAI-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@JonathanTsenAI)
[![X](https://img.shields.io/badge/X-@TsenJonathan-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/TsenJonathan)
<br>
[![Instagram](https://img.shields.io/badge/Instagram-@jonathan.tsen-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/jonathan.tsen/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Jonathan_Tsen-0A66C2?style=for-the-badge)](https://www.linkedin.com/in/jonathan-tsen/)

### 🎙️ Conheça meu primeiro SaaS

<a href="https://systemdesigncall.com/">
  <img src="https://systemdesigncall.com/og/default.png" alt="System Design Interviewer: treine entrevistas de system design em voz alta, com quadro branco e um entrevistador de IA" width="600">
</a>

**[System Design Interviewer](https://systemdesigncall.com/)**: pare de travar em entrevistas de system design.<br>
Aprenda com um curso grátis e treine em voz alta com um entrevistador de IA que vê seu quadro.

**[Experimentar →](https://systemdesigncall.com/)**

</div>

---

<div align="center">

Licença [MIT](./LICENSE) · Conhece alguém que sonha em pesquisar fora? **Manda este link.** 💛

</div>
