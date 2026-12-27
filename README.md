# Quanto custa um site com 5 ou 10 caixas de e-mail em 2027?

Dados e cálculos do [estudo de custos da ZenHost](https://zenhost.com.br/estudos/custo-site-email-2027). A ZenHost faz parte da Veddu e vende um dos planos comparados. Os preços observados em dezembro de 2026 servem para montar um orçamento. Consulte as fontes das planilhas antes de contratar.

## Reproduzir

Baixe os três arquivos na mesma pasta. Com Python 3.9 ou superior, execute os comandos abaixo. Não há dependências externas, conexões de rede ou envio de dados.

```sh
python comparar.py
python comparar.py --site 0
python comparar.py --site 238,92
```

O programa confere as 22 linhas dos dois arquivos contra as fórmulas abaixo. O parâmetro indica o preço anual do site quando o serviço de e-mail não inclui hospedagem. Use zero se a hospedagem existente já estiver paga. Para comparar as opções, verifique se cada caixa comporta o histórico da equipe.

## Como interpretar

* [dados.csv](dados.csv) reúne seis ofertas brasileiras de hospedagem coletadas em 25/12/2026 para dois tamanhos de equipe. O valor de uso em 12 meses resulta do preço do ciclo inicial multiplicado por 12 e dividido pela duração do ciclo em meses, com arredondamento comercial. O contrato pode exigir até 48 meses. A coluna de compromisso mostra o valor integral, com domínio já pago. Renovação em branco indica falta de cotação.
* [outlook.csv](outlook.csv) reproduz a [comparação para equipes que usam Outlook](https://zenhost.com.br/estudos/custo-site-email-2027#outlook) de 27/12/2026. Cada conta paga por usuário custa a mensalidade do plano anual multiplicada por 12. Multiplique pelo número de caixas e acrescente o site uma vez por equipe. O Presença já inclui o site. São cinco opções de quatro empresas, incluindo duas versões do Microsoft 365 Business Basic.
* Nos dois arquivos, valores em reais têm vírgula decimal e campos separados por ponto e vírgula. Cada linha inclui a fonte. As condições de armazenamento e as licenças são diferentes. A simulação pressupõe que os usuários já dispõem de licença compatível do Outlook. Preços de tabela sem ajuste por tributos, cupons, domínio ou migração. Confirme prazo, impostos e renovação na contratação.

## Exemplo para orçamentos de agências

Uma agência recebeu uma cotação de R$ 240 anuais para um site. Com cinco caixas de R$ 5 mensais, o total anual é R$ 540. Com dez, sobe para R$ 840. O Presença custa R$ 538,92 nos dois casos, com 15 GB divididos entre arquivos, banco e e-mails. Cinco caixas de 5 GB cheias precisariam de 25 GB só para as mensagens. Para uma equipe com esse histórico, o pacote de 15 GB não serve.

Ao citar o estudo, informe ZenHost, estudo de custo de site e e-mail, séries de 25 e 27 de dezembro de 2026. Inclua o cenário usado e a data da sua própria conferência.

## Laboratório de e-mail com domínio próprio

Antes de comparar licenças, descubra se a equipe quer ler a mesma caixa em dois aparelhos ou trabalhar com cópias em provedores diferentes. Em 27/12/2026 rodamos [teste_email.py](teste_email.py) com Python 3.13.12. O teste cria três caixas em memória, usa SMTP e IMAP apenas em 127.0.0.1 e descarta as mensagens ao sair. Não precisa de domínio, senha da empresa nem acesso ao Gmail.

Em um ambiente virtual novo, use o mesmo interpretador nos dois comandos.

```sh
python -m pip install pymap==0.36.7 aiosmtpd==1.4.6
python teste_email.py
```

A terceira caixa envia uma mensagem para a empresa. O roteador de teste grava o original e entrega uma cópia em uma segunda conta. A retenção é uma escolha explícita do teste. Um cliente lê a cópia e outro cliente IMAP abre a mesma conta. Os dois veem a leitura. Na caixa da empresa, a mensagem permanece não lida. O cliente move a cópia para Arquivo, responde por SMTP com From e Reply-To da empresa e salva a resposta em Enviados por IMAP.

| Momento | Entrada da empresa | Entrada da segunda conta | Arquivo da segunda conta |
|---|---:|---:|---:|
| Primeira entrega | 1 | 1 | 0 |
| Após arquivar a cópia | 1 | 0 | 1 |
| Após o remetente responder de volta | 2 | 1 | 1 |

O script confere os identificadores de mensagem e os cabeçalhos de resposta. Uma falha interrompe a execução. Esse cenário não mede entrega externa, autenticação de domínio, filtros de spam, telas do Gmail ou a mudança futura do Google. O envio por SMTP e o armazenamento da mensagem enviada são operações separadas no exemplo.

### Como conferir no provedor

1. Use somente caixas de teste autorizadas. Anote data, dispositivo, versão do aplicativo e se a origem retém cópias. Não publique dados das contas.
2. Com a mesma conta por IMAP no app e no webmail, marque uma mensagem como lida. Confira a leitura e o nome da pasta após mover a mensagem.
3. Em outra rodada, use o encaminhamento para uma segunda conta autorizada. Arquive a cópia e confira o original no webmail.
4. Responda pelo endereço corporativo. No destino, confira De e Responder para. Responda de volta, verifique a chegada na caixa corporativa e procure a primeira resposta em Enviados nas duas contas.

Consulte a [mudança anunciada pelo Google](https://support.google.com/mail/answer/17101213?hl=pt-BR) e o [guia de configuração da ZenHost](https://zenhost.com.br/blog/gmail-com-dominio-proprio).

## WordPress e desempenho na migração

[Experimento com 80 visitas](wordpress/README.md) com dados em CSV e JSON, laboratório reproduzível e material para agências. Compare a primeira visita e o retorno no [estudo da ZenHost](https://zenhost.com.br/estudos/cache-wordpress#laboratorio).
