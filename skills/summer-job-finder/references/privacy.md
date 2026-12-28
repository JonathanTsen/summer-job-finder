# Segurança e privacidade

## O que fica só no seu computador

- Perfil, CV, carta, planilha e e-mails escritos: na pasta `summer-job`, dentro da sua pasta de usuário. Nenhum servidor
  desta skill recebe nada, porque ela não tem servidor. Não há estatísticas de uso nem rastreadores.
- A senha de app, se você escolher conectar o e-mail: no Keychain (Mac), criptografada pelo Windows para o seu usuário
  (Windows), ou num arquivo que só o seu usuário lê (Linux).

## O que sai do computador

Nenhuma skill de IA funciona 100% desconectada. Isto sai, e para onde:

| O quê | Para quem |
|---|---|
| A conversa e o que a IA lê para trabalhar: seu CV, os rascunhos, as respostas dos professores | A empresa da IA que você usa (Anthropic no Claude, OpenAI no Codex), pelas regras da sua conta |
| Área, tema e nome das universidades pesquisadas | ShanghaiRanking, OpenAlex, a ferramenta de busca e os sites das universidades |
| Os e-mails que você aprovou, com o CV | Seu provedor de e-mail e o professor |

Se você guardar a pasta em um lugar sincronizado (iCloud, OneDrive, Google Drive), uma cópia vai para essa nuvem.

## O que protege você

- **Envio direto:** antes de cada lote, uma janela no seu computador mostra os destinatários e o anexo. Só sai se **você**
  clicar em Enviar. Pelo navegador não há essa janela: a IA mostra o lote na conversa e espera o seu sim.
- **Envio agendado:** a mesma janela mostra o horário de cada e-mail e só agenda se **você** clicar em Agendar. Depois, um
  programa fica rodando no seu computador até a fila acabar. Se um texto ou anexo mudar depois do seu sim, ele não sai. A
  fila e o registro, que inclui as respostas recebidas, ficam na pasta `contacts.outbox`, dentro de `summer-job`.
- **Anexos:** só PDF ou Word de dentro da pasta `summer-job`. Outro arquivo do computador é recusado.
- **Leitura do e-mail:** abre só mensagens dos professores da planilha, respostas aos seus e-mails e avisos de entrega que
  falhou, nunca anteriores ao contato. Os avisos podem ser baixados para saber de qual e-mail falam; os que não são da
  skill não são mostrados à IA. Nada é apagado nem marcado como lido.
- **Senha:** digitada numa janela do sistema, não passa pela conversa.
- **Código:** só a biblioteca padrão do Python, sem instalar pacotes. Um teste automático falha se um script passar a
  falar com um endereço desconhecido.

## O que você precisa saber

- Uma senha de app dá acesso à sua caixa de e-mail inteira. A skill usa só o necessário, mas outro programa rodando com o
  seu usuário poderia lê-la. Se isso incomoda, use o navegador, sem senha.
- A IA segue instruções, mas pode errar. Leia cada e-mail antes de aprovar.
- Permita os comandos um a um se não tiver certeza. Evite o modo que ignora permissões.

## Apagar tudo

1. Se houver e-mails agendados, diga "cancela a fila de e-mails".
2. Diga "desconecta meu e-mail", ou rode `mailer.py logout SEU_EMAIL`.
3. Apague a senha na página do provedor (no Gmail, https://myaccount.google.com/apppasswords).
4. Apague a pasta `summer-job`.

Achou um problema? Abra uma issue no GitHub, sem dados pessoais.
